# -*- coding: utf-8 -*-
"""1224-03 자석장난감 옛날 TV 뉴스.  run.py build.py sheet 이름 t,t,.. 칸수 너비 | make | audio"""
from core import *
EP = "1224-03"; SNAP1 = J["snap1"]; SNAP2 = J["snap2"]; SHUT = J["shut"]; OFF = 37.42       # 달라붙는 순간 / 뚜껑 닫힘 / TV 꺼짐
K0, K1 = .98, 1.52                                                     # 훅 사이에 끼는 초근접 컷
OFF = 39.10; LAST = ST[11]; P0, P1 = 3.30, round(ST[2], 3); A2 = 6.0; A5 = round(cap(6, 2) - .06, 3); CL = round(cap(7, 1) - .06, 3)
GL = [(K0 - .03, .14), (K1 - .03, .16), (P0 - .04, .15), (P1 - .04, .15), (A2 - .05, .16), (ST[3] - .05, .2), (ST[5] - .05, .18), (ST[6] - .05, .16)]
# ---------- 앵커 뒤 모니터: 지금 이 거실의 선물상자 ----------
MON = [((-85, 82, 126, 268), 1), ((233, 80, 453, 274), 0), ((577, 77, 805, 268), 1), ((-85, 389, 126, 578), 0), ((569, 392, 805, 586), 0)]
@lru_cache(None)
def monmask():
    o = np.zeros((h, w), np.float32); k = w / 768
    for (x0, y0, x1, y1), _ in MON: cx, cy, a, b = (x0 + x1) / 2 * k, (y0 + y1) / 2 * k, (x1 - x0) / 2 * k, (y1 - y0) / 2 * k; o = np.maximum(o, np.clip((1.02 - (np.abs((X_ - cx) / a) ** 7 + np.abs((Y_ - cy) / b) ** 7)) / .1, 0, 1))
    return o
S2 = json.load(open(os.path.join(H_, "s2v.json")))
def anchor(n, t):                                                   # 앵커 클립 + 모니터 속 거실
    a = np.asarray(clip(n, t - S2[n]["t0"] + J["clips"][n].get("sh", -1 / 16)), np.float32); r = onscreen(clip("roll", max(0, (t * .8) % 5 - 1)), "room", lock()); k = w / 768; o = Image.new("RGB", (w, h))
    for (x0, y0, x1, y1), v in MON: bx = [round(q * k) for q in (x0, y0, x1, y1)]; o.paste(r.crop([round(q * k) for q in ((205, 985, 545, 1290) if v else (190, 930, 735, 1340))]).resize((bx[2] - bx[0], bx[3] - bx[1]), Image.BICUBIC), bx[:2])
    g = np.asarray(o, np.float32); y = g @ np.array([.3, .59, .11], np.float32); g = (g * .55 + y[..., None] * .45) * 1.9 * np.array([.88, 1., 1.16], np.float32) + 22; g *= (1 + .10 * np.sin(Y_ / 5.5 + t * 9))[..., None]
    key = nd.gaussian_filter(np.clip((a[..., 2] - a[..., 0] + 12) / 14, 0, 1), 1.2) * monmask(); key = key[..., None] * .92; g = nd.gaussian_filter(g, (1.1, 1.1, 0)); return Image.fromarray(np.clip(a * (1 - key) + g * key, 0, 255).astype(np.uint8))
# ---------- 거실의 TV ----------
TVX, TVY, TVW, TVH = 374 / 768, 564 / 1360, 436 / 768, 322 / 1360
@lru_cache(None)
def tvmask(): return Image.open(os.path.join(H_, "그림", "tvmask.png")).resize((w, h), Image.LANCZOS)
@lru_cache(None)
def glow(): d = np.hypot((X_ / w - TVX) * .85, (Y_ / h - TVY - .03) * 1.15); return (np.exp(-(d / .30) ** 2) * .85)[..., None]
def tvpic(t, face, on):                                                # TV 유리 안에 보이는 화면 (켜짐 on: 0=한 줄 → 1=가득)
    tw, th = round(TVW * w), round(TVH * h); a = face.crop((0, round(.147 * h), w, round(.147 * h) + round(w * th / tw))).resize((tw, th), Image.BICUBIC); i = round(t * 30)
    n = static(i, 1.).crop((0, 0, tw, th)); a = Image.blend(a, n, max(.10, min(1, 1.15 - on * 1.05))); a = a.point(lambda v: min(255, int(v * 1.18 + 10)))
    q = Image.new("RGB", (tw, th)); q.paste(a); tx(ImageDraw.Draw(q), 30, th - 46, "DEC 24, 2026", 36, (255, 226, 70), "lt", 3); return q
def room(t, base, face=None, on=1., line=None, glass=""):
    im = base.copy(); f = 0.
    if face is not None:
        a = tvpic(t, face, on); o = im.copy(); hh = a.height if line is None else max(3, int(a.height * line)); o.paste((4, 5, 7), (0, 0, w, h)); a = a.resize((a.width, hh), Image.BILINEAR)
        if line is not None: a = a.point(lambda v: min(255, int(v * (1 + 1.6 * (1 - line)) + 90 * (1 - line))))
        o.paste(a, (round(TVX * w - a.width / 2), round(TVY * h - hh / 2))); im = Image.composite(o, im, tvmask()); f = (.85 + .15 * sin(t * 37) * sin(t * 23)) * (1 if line is None else .4 + .6 * line)
    b = np.asarray(im, np.float32); m = 1 - np.asarray(tvmask(), np.float32)[..., None] / 255; g = 1.5 - .42 * float(np.clip((t - TC) / TW, 0, 1)); b = b * (1.5 * m + g * (1 - m) + 1.6 * f * glow() * m * np.array([.85, 1., 1.25], np.float32)); return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))
PX, PY = (TVX - TVW / 2) / (1 - TVW), ((TVY - TVH / 2) - .147 * TVW) / (1 - TVW)                            # TV → 전체 화면으로 갈 때 안 움직이는 점
def rpic(on=1.): return onscreen(pic("room"), "room", lock(), on)
def s0(t):
    if K0 <= t < K1:
        u = t - K0; q = clip("clump", .06 + u * 1.15) if u < SNAP1 - .017 else clip("clump", u + .62)
        if abs(u - SNAP1) < .017: q = Image.blend(clip("clump", .06 + u * 1.15), q, .6)                    # 달라붙는 한 순간은 번지게
        return zoom(q, 1.0 + .05 * (t - K0), .5, .45)
    return room(t, rpic(ease((t - .04) / .16)), anchor("v1", t), ease((t - .12) / .45), None if t > .16 else .02 + .98 * ease(t / .16))
def s1(t):
    z0 = ST[1] - .35; u = ease((t - z0) / 1.0)
    if t < z0 + 1.0:                                                    # TV 속으로 부드럽게
        f = anchor("v1", t); r = room(t, rpic(), f, 1.); z = math.exp(math.log(1 / TVW) * u); k = 1 - 1 / z
        q = r.transform((w, h), Image.AFFINE, (1 / z, 0, PX * w * k, 0, 1 / z, PY * h * k), Image.BICUBIC); return Image.blend(q, f, ease((u - .72) / .28))
    if t < P0: return anchor("v1", t)
    return zoom(onscreen(pic("phone"), "phone", lock()), 1.10 + .03 * (t - P0), .50, .47)
def s2(t):
    if t < A2: return anchor("v2", t)
    im = zoom(clip("balls8", t - A2), 1.0 + .012 * (t - A2), .5, .55).copy(); d = ImageDraw.Draw(im)
    if t > cap(2, 1) - .02: tx(d, 360, 262, "6,979 SETS", 146, (255, 226, 70), "mm", 6)
    if t > cap(2, 2) + .02: tx(d, 360, 362, "RECALLED", 130, (250, 246, 230), "mm", 6)
    if t > cap(2, 3) + .3: tx(d, 360, 452, "SOLD ON SHEIN", 72, (250, 246, 230), "mm", 5)
    return im
def s3(t):
    im = zoom(clip("warehouse", t - ST[3]), 1.0 + .012 * (t - ST[3]), .5, .4).copy(); d = ImageDraw.Draw(im); d.rectangle([110, 226, 610, 586], (12, 20, 74)); d.rectangle([118, 234, 602, 578], None, (240, 232, 205), 3); d.line([150, 510, 570, 510], (240, 232, 205), 2); tx(d, 360, 544, "2026", 64, (250, 246, 230), "mm", 4)
    for j, (s, q) in enumerate((("OCT 29", cap(3, 0) + .15), ("NOV 19", cap(3, 1) + .05), ("DEC 10", cap(3, 2) + .1))):
        if t > q: tx(d, 150, 250 + j * 86, "WARNING %d" % (j + 1), 64, (250, 246, 230), "lt", 4); tx(d, 576, 250 + j * 86, s, 64, (255, 226, 70), "rt", 4)
    return im
S2T = cap(4, 2) + .52
def s4(t): return zoom(clip("two", max(0, t - S2T + SNAP2)), 1.0 + .02 * (t - ST[4]), .56, .5)
def s5(t):
    z = 1.18 + .05 * (t - ST[5]); im = zoom(pic("xray"), z, .5, .53).copy()
    if t > cap(5, 2) - .05:                                              # 붙은 자석 둘레에 자막기 동그라미
        a, b = w / z, h / z; x0, y0 = min(max(.5 * w - a / 2, 0), w - a), min(max(.53 * h - b / 2, 0), h - b); x, y = (395 / 768 * w - x0) * z, (713 / 1360 * h - y0) * z; r = 74; ImageDraw.Draw(im).ellipse([x - r, y - r, x + r, y + r], None, (225, 30, 30), 7)
    return im
def s6(t): return zoom(anchor("v3", t), 1.10, .5, .33) if t < A5 else zoom(clip("fire", t - A5), 1.0 + .015 * (t - A5), .45, .7)
def over(im, q): im = clean(im).copy(); im.paste(q, (0, 0), q); return im
S7 = round(cap(7, 3) - .30, 3)
def s7(t):
    if t < CL: return room(t, rpic(), anchor("v4", t), 1.)
    if t < S7: return over(zoom(clip("label", t - CL), 1.0 + .012 * (t - CL), .5, .6), head2("1", "SEARCH EVERY TOY"))
    return over(zoom(onscreen(clean(pic("search")), "search", web(t - S7 - .2)), 1.0 + .012 * (t - S7), .5, .55), head2("1", "SEARCH EVERY TOY"))
def s8(t): return over(clip("tin", max(0, t - (cap(8, 1) + 1.25 - SHUT))), head2("2", "TAKE THEM AWAY"))
def s9(t): return over(zoom(clip("er", t - ST[9]), 1.0 + .01 * (t - ST[9]), .5, .5), head2("3", "GO TO THE ER"))
def s10(t): n = sum(t > cap(10, 0) + .1 + .45 * j for j in range(3)); return onscreen(clean(room(t, pic("pov"), anchor("v5", t), 1., glass="pov")), "pov", todo(n) if n else todo(0))
def s11(t):
    base = onscreen(clip("roll", t - LAST), "room", lock())
    if t < OFF: return room(t, base, anchor("v6", t), 1.)
    u = (t - OFF) / .16
    if u < 1: return room(t, base, anchor("v6", t), 1., max(.012, 1 - ease(u)))
    v = (t - OFF - .16) / .3; im = room(t, base)
    if v < 1:                                                           # 가운데 한 점으로
        r = 26 * (1 - v) + 2; o = Image.new("L", (w, h), 0); x, y = TVX * w, TVY * h; ImageDraw.Draw(o).ellipse([x - r, y - r * .6, x + r, y + r * .6], int(255 * (1 - v * .6))); im.paste((235, 242, 255), (0, 0), o.filter(ImageFilter.GaussianBlur(4)))
    return im
SC = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]
def scene(t):
    if ST[1] - .35 <= t < ST[1]: return s1(t)
    if t >= TC and t < ST[8]: return s7(t)
    return SC[max(j for j in range(12) if ST[j] <= t + 1e-6)](t)
def frame(i):
    t = i / FPS; im = scene(t); m = (t - TC) / TW; o = None
    if m < 1: q = im.resize((w, h)) if im.size != (w, h) else im.copy(); hud(q, t); o = vhs(q, t, i, GL, rough=max(0, 1 - t / .5))
    if m >= 0:
        c = clean(im).copy(); q2 = hud2() if not ST[10] <= t < ST[11] else hud2().crop((0, 0, W, 300)); c.paste(q2, (0, 0), q2)
        if o is None: o = c
        else: e = H * (1.12 - 1.24 * ease(m)); k = np.clip((np.arange(H) - e) / 150 + .5, 0, 1)[:, None] * np.ones((1, W)); o = Image.composite(c, o, Image.fromarray((k * 255).astype(np.uint8)))      # 아래에서 위로 부드럽게 걷힘
    subs(o, t, 1080 if ST[10] <= t < ST[11] else 1330); a, b = tag("AI DRAMATIZATION"), tag("Source: U.S. CPSC (Dec 10, 2026)"); o.paste(a, (118, 272), a); o.paste(b, (132 + a.width, 272), b); return o
def mix():
    s = Snd(5); A = s.add; n = int(TOTAL * SR); x = np.arange(n) / SR; o = s.o
    o += (np.sin(2 * pi * 60 * x) * .5 + np.sin(2 * pi * 120 * x) * .3 + np.sin(2 * pi * 180 * x) * .12) * .010 * np.clip((TC + TW - x) / TW, 0, 1)                               # 험
    o += s.bp(s.r.standard_normal(n), 1500, 9000) * .008 * np.clip((TC + TW - x) / TW + .12, 0, 1)                                                                       # 쉿
    lfo = .75 + .25 * np.sin(2 * pi * .11 * x)                                                                                  # 낮은 신시사이저
    for f, a in ((55, 1), (55.35, .8), (82.4, .5), (110.3, .35), (130.8, .22)): o += np.tanh(1.5 * np.sin(2 * pi * f * x)) * a * .020 * lfo * np.minimum(1, x / 2.2)
    q = 2.4
    while q < OFF - .5: A(q, s.sl(95, 52, .5, 8), .075); A(q + .32, s.sl(90, 50, .4, 10), .045); q += 1.5                       # 심장 같은 느린 박동
    A(0, s.clack(), .20); A(.02, s.sl(120, 60, .4, 9), .22); A(0, s.nm(s.bp(s.nz(.55), 400, 9000) * np.exp(-s.X(.55) * 5)), .16)          # TV 켜짐
    for t0, d in GL: A(t0, s.nm(s.bp(s.nz(d), 700, 8000) * np.sin(pi * s.X(d) / d) ** .5), .075)
    def snap(q, a): A(q, s.clack(), a); A(q + .012, s.clack(), a * .7); A(q, s.nm(sum(s.ton(f, .9, k) for f, k in ((1870, 6), (2790, 8), (4130, 11), (930, 7)))), a * .42); A(q, s.sl(170, 48, .6, 7), a * .8)
    snap(K0 + SNAP1, .62); snap(S2T, .5); A(TC + .05, s.clack(), .26); A(TC + .05, s.swish(.6), .07); h = cap(8, 1) + 1.25; A(h, s.clack(), .32); A(h, s.nm(s.ton(410, .3, 14) + .6 * s.ton(890, .3, 18)), .16)
    [A(S7 + .2 + j * .054, s.tick(1500 + 250 * (j % 3)), .05) for j in range(14)]; A(OFF, s.clack(), .16); A(OFF, s.sl(900, 90, .3, 9), .07); r = s.nm(s.bp(s.nz(.6), 150, 900)) * np.sin(pi * s.X(.6) / .6); A(LAST + .9, r, .05)
    d0 = ST[9]; k = int((ST[10] - ST[9]) * SR); o[int(d0 * SR):int(d0 * SR) + k] += s.bp(s.r.standard_normal(k), 500, 7000) * .016 * np.minimum(1, np.minimum(np.arange(k), k - np.arange(k)) / 4000); return o
if __name__ == "__main__": main(frame, mix, EP)

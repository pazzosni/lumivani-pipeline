# -*- coding: utf-8 -*-
"""1224-02 루미바니 특집 뉴스.  run.py build.py clips | sheet 이름 t,t,.. 칸수 너비 | make | audio"""
from core import *
import core, glob
EP = "1224-02"; V = os.path.join(H_, "후보v2"); VY, VH = 205, 1350          # 영상이 놓이는 칸: y 205~1555 (704x880 → 1080x1350)
J = json.load(open(os.path.join(H_, "cuts.json"), encoding="utf-8")); CF = J["clips"]     # 이름 → {file, img, in, fast}
def prep():                                                            # 16fps → 30fps (중간 그림 만들기) + 빠른 구간은 원본 그대로
    ps = []
    for n, c in CF.items():
        p = os.path.join(V, c["file"] + ".mp4"); o = os.path.join(B, "k_%s.mp4" % c["file"])
        if os.path.exists(p) and not os.path.exists(o): ps.append(subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-vf", ("fps=30" if c.get("fast") else "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none") + ",scale=1080:1350:flags=lanczos,unsharp=5:5:0.35", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", o]))
    [p.wait() for p in ps]; print("clips", len(ps))
@lru_cache(3)
def frames_(n):
    c = CF[n]; o = os.path.join(B, "k_%s.mp4" % c["file"])
    if not os.path.exists(o): return [Image.open(os.path.join(H_, "%s_%s.png" % (EP, c["img"]))).convert("RGB").resize((1080, 1350), Image.LANCZOS)] if os.path.exists(os.path.join(H_, "%s_%s.png" % (EP, c["img"]))) else [Image.new("RGB", (1080, 1350), (60, 60, 80))]
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", o, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; z = 1080 * 1350 * 3
    return [r[i:i + z] for i in range(0, len(r) - z + 1, z)]
def clip(n, u):                                                        # u초째 그림. 끝나면 되돌아가며 이어짐
    F = frames_(n); c = CF[n]; a = round(c.get("in", 0) * 30); m = len(F); e = min(m, round(c["out"] * 30)) if "out" in c else m; k = max(0, round(u * 30)); L_ = e - a
    if L_ <= 1: k = min(a, m - 1)
    else: q = k % (2 * L_ - 2) if not c.get("hold") else min(k, L_ - 1); k = a + (q if q < L_ else 2 * L_ - 2 - q)
    f = F[k]; return (f if isinstance(f, Image.Image) else Image.frombytes("RGB", (1080, 1350), f)).convert("RGBA")
_c = [0]
def lay(fr, M, im, y=VY + VH / 2): _c[0] += 1; k = ("clip", _c[0]); put(fr, M, k, im, 540, y, 1.0); [MIP.pop(q) for q in list(MIP) if q[0] == k]
def base(fr, M, n, u):
    im = clip(n, u); dy = J["dy"].get(CF[n]["img"], 0)                  # 그림을 아래로 내려 위쪽에 큰 글자 자리를 만듦
    if dy: up = im.crop((0, 0, 1080, dy + 6)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(10)); q = Image.new("RGBA", (1080, 1350)); q.paste(up, (0, 0)); q.paste(im, (0, dy)); im = q
    bt = im.crop((0, 1030, 1080, 1350)).transpose(Image.FLIP_TOP_BOTTOM).resize((1080, 420)).filter(ImageFilter.GaussianBlur(12)); lay(fr, M, bt, VY + VH + 205); lay(fr, M, im)
new = lambda: Image.new("RGBA", (W, H), (0, 0, 0, 255))
def look(z, x=540, y=880, sh=0, t=0):                                  # 칸 밖(위쪽 띠 뒤)만 빼고 붙잡음
    hw = 540 / z; x = min(max(x, hw), 1080 - hw); s = np.array([[z, 0, 540 - x * z + sh * sin(t * 90)], [0, z, y - y * z + sh * cos(t * 77)], [0, 0, 1.]]); return s
def drift(t, a, b, z0, z1): return z0 + (z1 - z0) * ease((t - a) / max(.1, b - a))
# ---------------- 큰 화면·글자 ----------------
SCR = J["screen"]                                                      # 그림마다 큰 화면의 빈 자리 [x0,y0,x1,y1] (1080x1920 화면 기준)
@lru_cache(None)
def dcard(m, d_, n):
    im = grad(300, 330, (32, 78, 165), (8, 22, 60), 20).copy(); d = ImageDraw.Draw(im); d.rounded_rectangle([3, 3, 296, 326], 20, None, (130, 190, 255), 6); d.rectangle([12, 12, 288, 96], RED); d.text((150, 54), m, (255, 255, 255), font(74), "mm"); d.text((150, 192), d_, (255, 255, 255), font(146), "mm"); d.text((150, 294), "WARNING " + n, YEL, font(38), "mm"); return im
@lru_cache(None)
def sets():
    im = Image.new("RGBA", (900, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.text((450, 130), "6,979", (255, 255, 255), font(250), "mm", stroke_width=6, stroke_fill=(150, 0, 12)); d.rounded_rectangle([60, 270, 840, 404], 18, RED); d.text((450, 337), "SETS RECALLED", (255, 255, 255), font(92), "mm"); return im
@lru_cache(None)
def noinj(): im = grad(900, 230, (30, 66, 140), (10, 24, 60), 22).copy(); d = ImageDraw.Draw(im); d.rounded_rectangle([3, 3, 896, 226], 22, None, (255, 255, 255), 7); d.text((450, 76), "NO INJURIES", (255, 255, 255), font(98), "mm"); d.text((450, 172), "REPORTED SO FAR", (170, 205, 255), font(72), "mm"); return im
@lru_cache(None)
def lower3(n, a, b=None):                                              # 비스듬한 노랑 안내판 (1편과 다른 모양)
    h = 220 if b else 150; im = Image.new("RGBA", (1010, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(40, 0), (1010, 0), (970, h), (0, h)], INK); d.polygon([(200, 0), (1010, 0), (970, h), (160, h)], YEL); d.text((108, h / 2), n, (255, 255, 255), font(130 if b else 116), "mm")
    d.text((222, h / 2 - (46 if b else 0)), a, INK, font(fitsize(a, 720, 88)), "lm")
    if b: d.text((214, h / 2 + 50), b, (190, 8, 20), font(fitsize(b, 720, 74)), "lm")
    return im
def tip(fr, t, t0, n, a, b=None):
    if t >= t0: im = lower3(n, a, b); u = ease((t - t0) / .16); put(fr, I3, ("l3", n), im, 540 + (1 - u) * 1100, 412 if b else 390, 1.)
@lru_cache(None)
def board(n):
    im = Image.new("RGBA", (980, 500), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, s in enumerate(("SEARCH EVERY TOY", "TAKE MAGNET BALLS AWAY", "SWALLOWED ONE? GO TO ER")):
        if i < n: y = i * 166; d.polygon([(30, y), (980, y), (950, y + 150), (0, y + 150)], (255, 255, 255)); d.polygon([(30, y), (170, y), (140, y + 150), (0, y + 150)], RED); d.text((86, y + 75), str(i + 1), (255, 255, 255), font(104), "mm"); d.text((186, y + 75), s, INK, font(fitsize(s, 740, 80)), "lm")
    return im
@lru_cache(None)
def xr(): im = ic("xray").crop((60, 560, 940, 1130)); m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 26, 255); im.putalpha(m); ImageDraw.Draw(im).rounded_rectangle([3, 3, im.width - 4, im.height - 4], 26, None, (150, 215, 245), 8); return im
def xbig(fr, M, t, x, y, w, t0):                                       # 배만 크게: 붙어 있는 공 2개와 붉은 고리
    im = xr(); k = w / im.width * (pop((t - t0) / .25)); put(fr, M, "xr", im, x, y, k); Q = M @ mat(x, y, 0, k, k, 440 + 0, 285)
    if t > t0 + .1:
        for j in range(3): u = ((t - t0) * 1.3 + j / 3) % 1; ring(fr, Q, 462, 228, 80 + 170 * u, (255, 40, 40), 1 - u, 14)
        q = 5 * sin(t * 22); prop(fr, Q, "ball", 420 - q, 204, 118); prop(fr, Q, "ball", 505 + q, 256, 118)
# ---------------- 장면 ----------------
BT = 1.0; HB = [(-2.75, 1., 1.0), (-2.2, 1.1, 1.7), (-2.45, 1.45, 1.2), (-1.02, 1.3, 2.0), (-.9, .95, 1.2), (-.4, .8, 1.5), (3.0, .9, 1.9), (.2, .85, 1.2)]
def s0(fr, t):
    if t < BT: M = look(1.06 + .12 * t, 540, 900, 9, t); base(fr, M, "k1", t); redalert(fr, t, 1.1)
    else:
        u = t - BT; M = look(1.04 + .16 * math.exp(-u * 6), 540, 900, 5 + shake(t, BT, 52, .55), t); base(fr, M, "k2", u + CF["k2"].get("lead", 0)); redalert(fr, t, 1.1); bx, by = J["burst"]; tx, ty, D = 862, 490, 112
        for i, (an, ds, sz) in enumerate(HB):
            a = 1 - (1 - min(1, u / .30)) ** 3; b = ease((u - .34) / .18) ** 2; fx, fy = bx + cos(an) * 620 * ds, by + sin(an) * 640 * ds; cx, cy = tx + CL8[i][0] * D, ty + CL8[i][1] * D; x, y = (bx + (fx - bx) * a) * (1 - b) + cx * b, (by + (fy - by) * a) * (1 - b) + cy * b; r = (50 + (D * 1.5 * sz - 50) * a) * (1 - b) + D * 1.03 * b; q = 1 + .1 * math.exp(-max(0, u - .52) * 9) * cos((u - .52) * 45) if u > .52 else 1; prop(fr, I3, "ball", tx + (x - tx) * q, ty + (y - ty) * q + 6 * sin(t * 9), r, 0)
        if .52 < u < .85: ring(fr, I3, tx, ty, 170 + 600 * (u - .52), (255, 240, 120), 1 - (u - .52) / .33, 16)
        flash(fr, t, BT, (255, 235, 235), .1, 220)
def studio(fr, t, n, a, b, z0, z1, key, draw, x=540, sh=0., k=1.):     # 스튜디오 한 컷: 카메라가 밀거나 옆으로 흐름 + 큰 화면 그래픽도 같이 움직임
    u = (t - a) / max(.1, b - a); M = look(drift(t, a, b, z0, z1) + .16 * math.exp(-(t - a) * 9) * k, (200 if key[:3] == "sb2" else x + 24 * (u - .5)), 560, sh, t); base(fr, M, n, t - a); s = SCR[key]; draw(fr, M, (s[0] + s[2]) / 2, (s[1] + s[3]) / 2, s[2] - s[0])
def s1(fr, t):
    a = ST[1]; m = cap(1, 3) - .05; q = [cap(1, 1) + d for d in (.05, .45, .85)]; n, a0, b0 = ("b1", a, m) if t < m else ("b1b", m, ST[2])
    def dr(fr, M, x, y, w):
        if t < cap(1, 1): slam(fr, M, t, a + .12, "MUST-KNOW", x, y - 80, 150, (255, 255, 255), 10, (120, 0, 10), maxw=w * .86); slam(fr, M, t, a + .3, "NEWS TONIGHT", x, y + 90, 122, YEL, 10, maxw=w * .86)
        elif t < m: [put(fr, M, c, dcard(*c), x + (i - 1) * 300, y, slamk(t - q[i]) * .92) for i, c in enumerate((("OCT", "29", "1"), ("NOV", "19", "2"), ("DEC", "10", "3"))) if t >= q[i]]
        else: cluster(fr, M, x - 250, y, 112, t, m + .2); prop(fr, M, "case", x + 220, y, 430 * pop((t - m - .1) / .25), 4)
    studio(fr, t, n, a0, b0, 1.0 if n == "b1" else 1.10, 1.16 if n == "b1" else 1.02, "sb", dr, sh=sum(shake(t, z, 14) for z in q))
def lumi_small(n, t0, t):                                              # 2분할 아래 칸
    return clip(n, t - t0)
SP = J["split"]
def split(fr, t, top, tt, bot, tb, o):                                 # o=0 위 화면만 → 1 위아래 반반 → 2 아래 화면이 전체로
    y = 1500 - (1500 - 838) * ease(o) if o <= 1 else 838 - (838 - 215) * ease(o - 1); f = new(); base(f, look(1.0), top, tt); g = new(); base(g, look(1.0), bot, tb); e = ease(o) if o <= 1 else 1 - ease(o - 1); dy0 = -SP["top"] * min(1, o) ; T0 = f.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, -dy0)); fr.alpha_composite(T0)
    d1 = SP["bot"] * (e if o > 1 else 1); G = g.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, -d1)); fr.paste(G.crop((0, int(y), W, H)), (0, int(y)))
    if o < 2: d = ImageDraw.Draw(fr); d.rectangle([0, y - 9, W, y + 9], (255, 255, 255)); d.rectangle([0, y - 4, W, y + 4], RED); [d.rounded_rectangle([34, yy, 34 + ww, yy + 54], 8, NAVY + (255,)) or d.rectangle([34, yy, 46, yy + 54], RED) or d.text((62, yy + 27), tx, (255, 255, 255), font(34), "lm") for yy, ww, tx in ((y - 78, 250, "STUDIO"), (y + 24, 380, "FIELD REPORT")) if o > .6]
def s2(fr, t):
    a = ST[2]; o = cap(2, 2) - .08
    def dr(fr, M, x, y, w): slam(fr, M, t, a + .1, "LATEST RECALL", x, y, 104, YEL, 10, maxw=w - 10) if t < cap(2, 1) else put(fr, M, "sets", sets(), x, y, slamk(t - cap(2, 1)) * (w / 900.))
    if t < o: studio(fr, t, "b2", a, o, 1.0, 1.06, "sb2", dr, sh=shake(t, cap(2, 1), 20))
    else: split(fr, t, "b2s" if t > cap(2, 3) - .1 else "b2", t - (cap(2, 3) - .1 if t > cap(2, 3) - .1 else a), "l0", t - o, min(1, (t - o) / .22)); stampin(fr, I3, t, o + .15, "SOLD ON SHEIN", 330, 400, 62, -3, RED)
def s3(fr, t):
    a = ST[3]; b = cap(3, 1) - .06
    if t < b: f = min(1, max(0, (t - a - .35) / .25)); split(fr, t, "b2s", 1 + t - a, "l1", t - a, 1 + f)
    else:
        hit = cap(3, 3) + .1; M = look(1.02 + .05 * (t - b) + .14 * punch(t, hit, .1), 540, 900, shake(t, hit, 34, .4), t); v0 = CF["l2"]["snap"] - (hit - t); base(fr, M, *(("l2", v0) if v0 < CF["l2"]["end"] else ("l2b", v0 - CF["l2"]["end"]))); P0, P1 = J["paws"]; C_ = ((P0[0] + P1[0]) / 2, (P0[1] + P1[1]) / 2 + 80); D = 146
        u = ease((t - hit + .22) / .22) ** 3; s = pop((t - b - .1) / .25)
        for i, p in enumerate((P0, P1)): j = 6 * sin(t * 30 + i * 2) * ease((t - hit + 1.2) / 1.0) * (t < hit); g_ = (i - .5) * D * .92 * (1 + .12 * math.exp(-max(0, t - hit) * 9) * cos((t - hit) * 50)); x1 = C_[0] + g_ * .45; y1 = C_[1] + g_ * .89; prop(fr, M, "ball", p[0] + (x1 - p[0]) * u + j, p[1] - 62 + (y1 - p[1] + 62) * u, D * s)
        if t < hit and t > b + .3:
            for k in range(3): v = ((t * 2.2 + k / 3) % 1); [ring(fr, M, P[0], P[1] - 62, 80 + 70 * v, (255, 222, 40), (1 - v) * .8, 8) for P in (P0, P1)]
        elif t >= hit: v = (t - hit) / .4; ring(fr, M, *C_, 100 + 420 * v, (255, 240, 120), max(0, 1 - v), 18)
        slam(fr, I3, t, hit, "SNAP!", 540, 385, 160, YEL, 18, (150, 0, 12), -5)
def s4(fr, t):
    a = ST[4]; m = cap(4, 2) - .06; g = cap(4, 4) - .04
    if t < m:
        def dr(fr, M, x, y, w): xbig(fr, M, t, x, y, w * 1.0, a + .08)
        studio(fr, t, "b3", a, m, 1.0, 1.06, "sb2x", dr, sh=shake(t, cap(4, 1), 18)); redalert(fr, t, .7); stampin(fr, I3, t, cap(4, 1) + .25, "DEADLY", 300, 700, 100, -7, (255, 255, 255), RED)
    else:
        def dr(fr, M, x, y, w): put(fr, M, "ni", noinj(), x, y, pop((t - m) / .22) * w / 1010) if t < g else slam(fr, M, t, g, "ACT TONIGHT", x, y, 170, YEL, 16, maxw=w * .84)
        studio(fr, t, "b3b", m, ST[5], 1.02, 1.12, "sb", dr, sh=shake(t, g, 20))
def field(fr, t, n, a, b, z0, z1, x=540, sh=0., lead=0.): u = (t - a) / (b - a); M = look(drift(t, a, b, z0, z1) + .14 * math.exp(-(t - a) * 9), x + 50 * (u - .5), 900, sh + 2.2, t * .12 if not sh else t); base(fr, M, n, t - a + lead); return M
def s5(fr, t):
    a = ST[5]; c = cap(5, 2) - .05; field(fr, t, "l3", a, ST[6], 1.03, 1.12); tip(fr, t, a + .06, "1", "SEARCH EVERY TOY", "CPSC.GOV/RECALLS")
    if t > c: put(fr, I3, "srch", srch(int(min(1, (t - c) / .8) * 14)), 540, 1135, pop((t - c) / .22) * .95)
@lru_cache(None)
def srch(n):
    im = Image.new("RGBA", (860, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([4, 4, 856, 146], 72, (255, 255, 255), (12, 60, 130), 12); d.ellipse([46, 42, 98, 94], None, (12, 60, 130), 11); d.line([(92, 88), (118, 114)], (12, 60, 130), 13); d.text((148, 76), "magnetic balls"[:n] + "|", INK, fontb(74), "lm"); return im
def s6(fr, t):
    a = ST[6]; c = cap(6, 2) - .05
    if t < c: field(fr, t, "l4b", a, c, 1.04, 1.10)
    else: field(fr, t, "l4", c, ST[7], 1.16, 1.04, sh=shake(t, c + J["slam"], 40, .4)); flash(fr, t, c + J["slam"], (255, 255, 255), .08, 120)
    tip(fr, t, a + .06, "2", "TAKE THEM AWAY")
def s7(fr, t): a = ST[7]; b = cap(7, 2) - .04; field(fr, t, "l5", a, ST[8], 1.03, 1.14, sh=shake(t, b, 24)); redalert(fr, t, .75); tip(fr, t, a + .06, "3", "GO TO THE ER NOW"); stampin(fr, I3, t, cap(7, 3), "DON'T WAIT", 800, 575, 74, -6)
def s8(fr, t):
    a = ST[8]; m = cap(8, 3) - .05; n = sum(t > a + .2 + i * .45 for i in range(3)); N, a0, b0 = ("b4", a, m) if t < m else ("b1b", m, ST[9])
    studio(fr, t, N, a0, b0, 1.0 if N == "b4" else 1.10, 1.08 if N == "b4" else 1.03, "sb", lambda fr, M, x, y, w: put(fr, M, ("bd", n), board(n), x, y + 26, .82)); prop(fr, I3, "save", 850, 1085, 190 * pop((t - m) / .25) * (1 + .05 * sin(t * 12)), wob(t, .5, 5)) if t > m else None
def s9(fr, t):
    a = ST[9]; m = cap(9, 2) - .05; N, a0, b0 = ("c1", a, m) if t < m else ("c2", m, TOTAL); studio(fr, t, N, a0, b0, 1.0 if N == "c1" else 1.08, 1.08 if N == "c1" else 1.0, "c", lambda fr, M, x, y, w: put(fr, M, ("bd", 3), board(3), x, y + 26, .76))
    if t < m: prop(fr, I3, "share", 150, 1120, 170 * pop((t - a) / .25) * (1 + .05 * sin(t * 12)), wob(t, .5, 5)); prop(fr, I3, "save", 930, 1120, 170 * pop((t - a - .1) / .25) * (1 + .05 * sin(t * 12)), wob(t, .5, 5, 2))
SC = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9]; NM = dict(B="BANI  |  ANCHOR", L="LUMI  |  REPORTER")
def scene(i, t): fr = new(); SC[i](fr, t); return fr
def frame(i):
    t = i / FPS; k = max(j for j in range(len(SC)) if ST[j] <= t + 1e-6); near = [b for b in (k, k + 1) if 0 < b < len(SC) and b != 3 and abs(t - ST[b]) < .11]; fr = wipe(lambda: scene(near[0] - 1, t), lambda: scene(near[0], t), t, ST[near[0]]) if near else scene(k, t)
    w = LN[k]["who"]; same = k and LN[k - 1]["who"] == w; hud(fr, t, NM[w], t0=-1 if same or not k else ST[k]); subs(fr, t); return fr
def mix():
    s = Snd(11); A = s.add; bo = lambda q, a=.26: A(q, s.boom(), a)
    for i in range(9): A(i * .11, s.boom()[:int(.16 * SR)], .10 + .018 * i); A(i * .11 + .03, s.nm(s.bp(s.nz(.06), 200, 2500) * np.exp(-s.X(.06) * 60)), .10)
    A(0, s.beep(740, .1), .05); A(.2, s.beep(988, .1), .05); A(BT, s.boom(), .42); A(BT, s.rip(), .28); A(BT + .52, s.clack(), .45); A(BT + .55, s.clack(), .32); s.sting(ST[1] - .32, .085); x = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(UP, S["bgm"]), "-t", str(TOTAL - ST[1]), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(x, np.float32).astype(float); x *= .11 / np.sqrt(np.mean(x ** 2)) * 10 ** (-17 / 20); n = int(.4 * SR); x[-n:] *= np.linspace(1, 0, n); x[:n] *= np.linspace(0, 1, n); A(ST[1], x, 1.); s.bed(.030, ST[1], TOTAL - .1)
    for i, b in enumerate(ST[1:-1]): A(b - .15, s.swish(), .15)
    bo(ST[1] + .12, .24); bo(ST[1] + .3, .2); [bo(cap(1, 1) + d, .24) for d in (.05, .45, .85)]; A(cap(1, 3), s.popn(), .12); bo(cap(2, 1), .3); A(cap(2, 2) - .1, s.swish(.26), .16); h = cap(3, 3) + .1; A(ST[3] + .35, s.swish(.28), .14); A(h - .3, s.swish(.3), .12); A(h, s.clack(), .55); A(h + .03, s.clack(), .4); bo(h, .28)
    A(ST[4] + .1, s.beep(660, .1), .05); A(ST[4] + .5, s.beep(660, .1), .05); bo(cap(4, 1) + .25, .3); A(cap(4, 2), s.popn(), .12); bo(cap(4, 4), .3)
    for i in (5, 6, 7): bo(ST[i] + .06, .2); A(ST[i] + .06, s.ton(1320, .4, 8), .06)
    [A(cap(5, 2) + i * .058, s.tick(1500 + 300 * (i % 3)), .10) for i in range(14)]; q = cap(6, 2) - .05 + J["slam"]; bo(q, .4); A(q, s.nm(s.ton(420, .5, 9) + .7 * s.ton(1130, .5, 12) + .5 * s.bp(s.nz(.5), 800, 6000) * np.exp(-s.X(.5) * 30)), .28); bo(cap(7, 2) - .04, .3); bo(cap(7, 3), .2)
    [A(ST[8] + .2 + i * .45, s.popn(), .14) for i in range(3)]; A(cap(8, 3), s.ton(1047, .4, 8) + s.ton(1568, .4, 8), .05); A(ST[9] + .1, s.popn(), .14); return s.o
if __name__ == "__main__": prep() if sys.argv[1] == "clips" else main(frame, mix, EP)

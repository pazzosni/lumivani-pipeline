# -*- coding: utf-8 -*-
"""1223-02 일러스트 얼굴 뉴스 시험편.  run.py build.py preview 0,1,2 | sheet 이름 | make 이름"""
import os, sys, json, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(H_); B = os.path.join(H_, "_build")
W, H, FPS, SR, SS = 1080, 1920, 30, 48000, 2
C = json.load(open(os.path.join(H_, "script.json"), encoding="utf-8")); LG = C["lang"]; S = C[LG]; U = S["ui"]
T = json.load(open(os.path.join(H_, "timeline.json"), encoding="utf-8")); TOTAL = T["total"]; LN = T["lines"]
assert T["lang"] == LG, "언어를 바꿨으면 voice.py 를 먼저 다시 돌리세요"
PL = json.load(open(os.path.join(H_, "place.json"), encoding="utf-8")) if os.path.exists(os.path.join(H_, "place.json")) else dict(bg=None)
BLUE, RED, YEL, INK = (52, 132, 255), (228, 38, 44), (255, 222, 40), (30, 34, 44)
# ---- 시점 (자막 조각에서 자동으로 가져옴) ----
HOOKB, NEWS = 1.0, 3.0
cp = lambda l, c: LN[l]["caps"][min(c, len(LN[l]["caps"]) - 1)][1]
T_PDF, T_FAN, T_QR, T_PH, T_LOG = NEWS + .1, cp(1, 3), LN[2]["start"] - .05, cp(2, 1), cp(2, 2) - .1
EXPR = [(0, "05"), (NEWS, "01"), (T_QR, "06"), (T_LOG, "07")]
ICON_Y, CAP_Y, FACE_CX, CHIN, FS = 1165, 1385, 540, 985, .80       # 아이콘 가운데, 자막 위, 얼굴 가운데·턱 위치, 얼굴 크기

ease = lambda x: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., x)))
def pop(u):                                                          # 0→1, 살짝 넘쳤다 돌아옴
    u = max(0., min(1., u)); return 1 - math.exp(-6 * u) * math.cos(9 * u)
def font(s, x=True):
    if LG == "ko":
        f = ImageFont.truetype(r"C:\Windows\Fonts\NotoSansKR-VF.ttf", int(s)); f.set_variation_by_axes([900 if x else 600]); return f
    return ImageFont.truetype(os.path.join(UP, "fonts", "Inter-ExtraBold.otf" if x else "Inter-Bold.otf"), int(s))
def fit(t, s, w, x=True):
    while font(s, x).getlength(t) > w: s -= 2
    return font(s, x)
def cv(w, h): im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def R(d, b, r, fill, ol=None, w=0): d.rounded_rectangle([v * SS for v in b], r * SS, fill, ol, w * SS)
def done(im, sh=16):                                                 # 그림자 붙이고 원래 크기로
    im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS); o = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
    a = Image.new("L", o.size, 0); a.paste(im.getchannel("A").point(lambda v: v * 120 // 255), (40, 40 + sh // 2)); o.putalpha(a.filter(ImageFilter.GaussianBlur(sh))); o.alpha_composite(im, (40, 40)); return o
def put(fr, im, cx, cy, k=1., ang=0., a=1.):
    if k <= .02 or a <= .01: return
    if k != 1: im = im.resize((max(2, round(im.width * k)), max(2, round(im.height * k))), Image.BICUBIC)
    if ang: im = im.rotate(ang, Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    x, y = round(cx - im.width / 2), round(cy - im.height / 2); sx, sy = max(0, -x), max(0, -y)
    if sx < im.width and sy < im.height and x < W and y < H: fr.alpha_composite(im, (max(0, x), max(0, y)), (sx, sy))
def glow(col, r):
    y, x = np.mgrid[-r:r, -r:r] / r; a = np.clip(1 - np.hypot(x, y), 0, 1) ** 1.7 * 255
    o = np.zeros((2 * r, 2 * r, 4), np.uint8); o[..., :3] = col; o[..., 3] = a; return Image.fromarray(o)
# ---- 아이콘 ----
def envelope():
    im, d = cv(400, 270); R(d, (4, 4, 396, 266), 26, (238, 246, 255), BLUE, 8)
    d.line([(14 * SS, 256 * SS), (160 * SS, 132 * SS)], (150, 190, 245), 7 * SS); d.line([(386 * SS, 256 * SS), (240 * SS, 132 * SS)], (150, 190, 245), 7 * SS)
    d.polygon([(14 * SS, 14 * SS), (386 * SS, 14 * SS), (200 * SS, 166 * SS)], (206, 226, 255)); d.line([(14 * SS, 16 * SS), (200 * SS, 166 * SS), (386 * SS, 16 * SS)], BLUE, 8 * SS, "curve")
    d.ellipse([158 * SS, 112 * SS, 242 * SS, 196 * SS], RED); tree(d, 200, 153, 27, (255, 255, 255)); return done(im)
def tree(d, x, y, s, c):
    for j, w in enumerate((.55, .8, 1.)): t = y - s + j * s * .55; d.polygon([(x * SS, t * SS), ((x - s * w * .8) * SS, (t + s * .8) * SS), ((x + s * w * .8) * SS, (t + s * .8) * SS)], c)
    d.rectangle([(x - s * .14) * SS, (y + s * .8) * SS, (x + s * .14) * SS, (y + s * 1.15) * SS], c)
def qr(sz, col, bad=True):
    """찍히지 않는 가짜 무늬: 모서리 표식 하나를 빼고(진짜는 3개) 가운데에 경고 표시, 나머지는 무작위 점"""
    n = 21; m = (np.random.default_rng(1223).random((n, n)) < .5)
    for a, b in ((0, 0), (0, 14)): m[a:a + 8 if a == 0 else n, max(0, b - 1):b + 8] = False
    im, d = cv(sz, sz); R(d, (0, 0, sz, sz), sz * .08, (255, 255, 255), col, max(3, sz // 45)); p = sz * .1; u = (sz - 2 * p) / n
    for i in range(n):
        for j in range(n):
            if m[i, j]: d.rectangle([(p + j * u) * SS, (p + i * u) * SS, (p + (j + 1) * u) * SS, (p + (i + 1) * u) * SS], col)
    for a, b in ((0, 0), (0, 14)):
        x, y = p + b * u, p + a * u; R(d, (x, y, x + 7 * u, y + 7 * u), u, col); R(d, (x + u, y + u, x + 6 * u, y + 6 * u), u * .6, (255, 255, 255)); R(d, (x + 2 * u, y + 2 * u, x + 5 * u, y + 5 * u), u * .5, col)
    if bad:
        c, r = sz / 2, sz * .17; d.polygon([(c * SS, (c - r * 1.15) * SS), ((c - r * 1.2) * SS, (c + r * .9) * SS), ((c + r * 1.2) * SS, (c + r * .9) * SS)], YEL, (255, 255, 255), int(sz * .02) * SS)
        R(d, (c - r * .12, c - r * .5, c + r * .12, c + r * .3), r * .1, INK); d.ellipse([(c - r * .14) * SS, (c + r * .45) * SS, (c + r * .14) * SS, (c + r * .72) * SS], INK)
    return im
def tx(d, cx, cy, t, f, c): d.text((cx * SS, cy * SS), t, c, f, "mm")
def pdf():
    im, d = cv(290, 370); R(d, (4, 4, 286, 366), 16, (255, 255, 255), (205, 210, 220), 3)
    R(d, (4, 4, 286, 60), 16, RED); d.rectangle([4 * SS, 40 * SS, 286 * SS, 60 * SS], RED); tx(d, 145, 33, "PDF", font(34 * SS), (255, 255, 255))
    tree(d, 145, 105, 34, (28, 140, 80)); tx(d, 145, 170, U["invite"], fit(U["invite"], 32 * SS, 250 * SS), INK); tx(d, 145, 202, U["dinner"], fit(U["dinner"], 26 * SS, 250 * SS, False), (90, 98, 112))
    q = qr(120, INK, False); im.alpha_composite(q, (85 * SS, 222 * SS)); return done(im)
def qrcard(): im = qr(350, RED); return done(im)
def phone(scan):
    im, d = cv(210, 372); R(d, (0, 0, 210, 372), 34, INK); R(d, (11, 11, 199, 361), 25, (232, 238, 248)); R(d, (78, 19, 132, 31), 6, INK)
    im.alpha_composite(qr(138, RED, False), (36 * SS, 102 * SS)); 
    for x, y, a, b in ((24, 90, 1, 1), (186, 90, -1, 1), (24, 252, 1, -1), (186, 252, -1, -1)):
        d.line([((x + a * 34) * SS, y * SS), (x * SS, y * SS), (x * SS, (y + b * 34) * SS)], BLUE, 7 * SS, "curve")
    y = 96 + 150 * scan; R(d, (22, y - 3, 188, y + 3), 3, BLUE); R(d, (24, 290, 186, 334), 20, BLUE); tx(d, 105, 312, U["rsvp"], fit(U["rsvp"], 26 * SS, 140 * SS), (255, 255, 255)); return done(im)
def login(n):
    im, d = cv(470, 350); R(d, (3, 3, 467, 347), 20, (255, 255, 255), RED, 6); R(d, (6, 6, 464, 50), 16, (226, 229, 236)); d.rectangle([6 * SS, 34 * SS, 464 * SS, 50 * SS], (226, 229, 236))
    for i, c in enumerate(((240, 96, 90), (245, 190, 70), (90, 200, 110))): d.ellipse([(22 + i * 24) * SS, 20 * SS, (37 + i * 24) * SS, 35 * SS], c)
    R(d, (104, 15, 446, 41), 13, (255, 255, 255)); d.text((122 * SS, 28 * SS), "http://?????", RED, font(18 * SS), "lm")
    tx(d, 235, 84, U["signin"], font(38 * SS), INK)
    for y, t in ((116, U["mail"]), (188, "" if n else U["pw"])):
        R(d, (50, y, 420, y + 58), 12, (244, 246, 250), (170, 178, 192), 3); d.text((70 * SS, (y + 29) * SS), t, (130, 138, 152), font(24 * SS, False), "lm")
    for i in range(n): d.ellipse([(72 + i * 30) * SS, 209 * SS, (88 + i * 30) * SS, 225 * SS], INK)
    R(d, (50, 264, 420, 322), 14, (112, 84, 200)); tx(d, 235, 293, U["next"], font(28 * SS), (255, 255, 255)); return done(im)
def stamp(t):
    f = font(76 * SS); w = int(f.getlength(t) / SS) + 60; im, d = cv(w, 116); R(d, (4, 4, w - 4, 112), 16, (255, 255, 255), RED, 9); tx(d, w / 2, 58, t, f, RED); return done(im, 10)
ENV, QR, PDF, STAMP = envelope(), qrcard(), pdf(), stamp(U["fake"]); PH = [phone(i / 11) for i in range(12)]; LOGIN = [login(n) for n in range(9)]
GB, GR = glow((40, 130, 255), 420), glow((255, 30, 30), 460)
# ---- 얼굴 ----
FC = {f[:2]: Image.open(os.path.join(H_, "faces", f)).convert("RGBA") for f in os.listdir(os.path.join(H_, "faces"))}
MR = (380, 660, 622, 835)                                            # 입 자리(살색뿐인 네모)
def face(e, m, bl):
    im = FC[e].copy()
    if bl:
        im = FC["04"].copy(); im.paste(FC[e].crop(MR), MR[:2])
        if e == "07": im.paste(FC[e].crop((675, 300, 800, 480)), (675, 300))
    if m: im.paste(FC[m].crop(MR), MR[:2])
    return im
from functools import lru_cache
face = lru_cache(64)(face)
def voice():
    v = np.zeros(int(TOTAL * SR))
    for l in LN:
        s, sr = sf.read(os.path.join(B, f"l{l['i']}.wav")); n = int(len(s) * SR / sr); s = np.interp(np.arange(n) / SR, np.arange(len(s)) / sr, s) if sr != 24000 else up2(s)
        s *= .11 / np.sqrt(np.mean(s ** 2)); i = int(l["start"] * SR); s = s[:len(v) - i]; v[i:i + len(s)] += s
    return v
def up2(s): return np.fft.irfft(np.pad(np.fft.rfft(s), (0, len(s) // 2)), 2 * len(s)) * 2
VO = voice(); NF = round(TOTAL * FPS)
ENVL = np.array([np.sqrt(np.mean(VO[max(0, int((i - .3) * SR / FPS)):int((i + 1.3) * SR / FPS)] ** 2) + 1e-12) for i in range(NF)])
def mouths():                                                        # 4프레임(0.13초) 이상 유지 = 초당 7.5번 이하
    o, cur, held = [], None, 9
    for i, e in enumerate(ENVL):
        want = None if e < .028 else "03" if e < .10 else "02"
        if want == cur and want and held >= 6: want = "03" if cur == "02" else "02"      # 길게 이어지면 번갈아
        if want != cur and held >= 4: cur, held = want, 0
        held += 1; o.append(cur)
    return o
MO = mouths(); BLINK = [t for t in np.arange(3.7, TOTAL, 2.4)]
def draw_face(fr, t, i):
    k = [j for j, x in enumerate(EXPR) if x[0] <= t + 1e-6][-1]; t0, e = EXPR[k]; m = MO[i]
    if m == '02' and e != '01': m = '05'                             # 놀람·의심·당황은 웃는 입 대신 동그란 입
    im = face(e, m if m else None, any(0 <= t - b < .1 for b in BLINK) and t - t0 > .3)
    u = t - t0; sc = FS
    if k == 0: sc *= 0.88 + .12 * pop(t / .3) if t < .3 else 1        # 0초: 톡 튀어나옴
    elif u < .15: sc *= 1 + .13 * math.sin(math.pi * u / .15)
    if 0 <= t - HOOKB < .22: sc *= 1 + .16 * math.sin(math.pi * (t - HOOKB) / .22)
    talk = min(1, ENVL[max(0, i - 2):i + 3].mean() / .08); ang = 2.8 * math.sin(2 * math.pi * 1.55 * t) * talk; dy = -11 * abs(math.sin(2 * math.pi * 1.55 * t)) * talk
    s = im.resize((round(1000 * sc), round(1000 * sc)), Image.LANCZOS); px, py = 500 * sc, 872 * sc                  # 턱을 축으로
    s = s.rotate(ang, Image.BICUBIC, center=(px, py)); fr.alpha_composite(s.crop((0, 0, s.width, s.height)), (max(0, round(FACE_CX - px)), max(0, round(CHIN - py + dy))), (max(0, round(px - FACE_CX)), max(0, round(py - dy - CHIN))))
# ---- 배경 ----
def background():
    if PL.get("bg"):
        im = Image.open(os.path.join(H_, PL["bg"])).convert("RGBA"); k = PL["scale"] * W / im.width; nx, ny = PL["neck"]     # 목(턱 밑) 위치를 화면 (540, CHIN)에 맞춤
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x, y = round(nx * k - FACE_CX), round(ny * k - PL.get("neck_y", CHIN))
        assert x >= 0 and y >= 0 and x + W <= im.width and y + H <= im.height, ("배경이 화면을 못 채움", x, y, im.size); return im.crop((x, y, x + W, y + H))
    im = Image.new("RGBA", (W, H), (206, 216, 224)); d = ImageDraw.Draw(im); d.rounded_rectangle([170, 1000, 910, 1960], 150, (250, 250, 252)); d.rectangle([470, 880, 610, 1040], (240, 200, 165)); d.polygon([(505, 1030), (575, 1030), (590, 1600), (490, 1600)], (40, 90, 200)); return im
BG = background()
# ---- 글자 ----
def caption(txt, size=88):
    runs, acc = [], False
    for j, p in enumerate(txt.split("*")):
        if p: runs.append((p, j % 2))
    while font(size).getlength("".join(p for p, _ in runs)) > 960: size -= 2
    f = font(size); im = Image.new("RGBA", (W, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = sum(f.getlength(p) for p, _ in runs)
    for lay in (0, 1):                                                                       # 테두리를 다 그린 뒤 글자
        x = (W - w) / 2
        for p, a in runs: d.text((x, 85), p, YEL if a else (255, 255, 255), f, "lm", stroke_width=0 if lay else 11, stroke_fill=(0, 0, 0)); x += f.getlength(p)
    return im
CAPS = [(c[1], c[2], caption(c[0].strip())) for l in LN for c in l["caps"]]
CAPS = [(a if j else 0, (CAPS[j + 1][0] if j + 1 < len(CAPS) and CAPS[j + 1][0] - b < .7 else b + .4), im) for j, (a, b, im) in enumerate(CAPS)]
def band():
    im = Image.new("RGBA", (W, 128), RED + (255,)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 7], (255, 255, 255)); d.rectangle([0, 121, W, 128], (255, 255, 255)); f = fit(S["band"], 76, 740)
    w = f.getlength(S["band"]); d.text((W / 2, 65), S["band"], (255, 255, 255), f, "mm")
    for sx in (-1, 1):
        for q in range(9):
            x = W / 2 + sx * (w / 2 + 50 + q * 40)
            if abs(x - W / 2) < W / 2 + 40: d.polygon([(x - 16, 95), (x + 2, 33), (x + 20, 33), (x + 2, 95)], YEL)
    return im
BAND = band()
def source():
    f = fit(S["source"], 30, 960, False); w = f.getlength(S["source"]); im = Image.new("RGBA", (int(w) + 44, 54), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, im.width - 1, 53], 14, (0, 0, 0, 165)); d.text((im.width / 2, 27), S["source"], (255, 255, 255), f, "mm"); return im
SRC = source(); PR = np.random.default_rng(7); BITS = [(PR.uniform(0, 6.283), PR.uniform(500, 1500), PR.uniform(-700, 700), PR.integers(0, 3), PR.uniform(16, 38)) for _ in range(34)]
def glows(fr, t):                                                    # 빛은 얼굴 뒤에
    if t < HOOKB: put(fr, GB, 540, ICON_Y, 1.0 + .12 * math.sin(t * 14))
    elif t < NEWS or t >= T_LOG: put(fr, GR, 540, ICON_Y, 1.05 + .12 * math.sin(t * 16))
    elif T_QR <= t < T_PH: put(fr, GR, 540, ICON_Y, .9 + .1 * math.sin(t * 15))
def icons(fr, t):
    y = ICON_Y
    if t < HOOKB:
        jit = max(0, t - .6) / .4; put(fr, ENV, 540 + 9 * jit * math.sin(t * 75), y, .97 * (.7 + .3 * pop(t / .25)) * (1 + .12 * jit), 5 * jit * math.sin(t * 60) - 3)
    elif t < NEWS:
        u = t - HOOKB; pass
        for a, v, r, c, s in BITS:
            if u < .75: q = Image.new("RGBA", (int(s), int(s * .7)), ((238, 246, 255), BLUE, RED)[c] + (255,)); put(fr, q, 540 + math.cos(a) * v * u, y + math.sin(a) * v * u + 1100 * u * u, 1, r * u, min(1, (.75 - u) * 4))
        k = 1.7 - .7 * ease(u / .14) if u < .14 else 1 + .1 * math.exp(-(u - .14) * 9) * math.sin((u - .14) * 34); end = ease((t - NEWS + .12) / .12); put(fr, QR, 540, y - 2, k * (1 - end) * (1 + .025 * math.sin(t * 9)), 14 * math.exp(-u * 9) + 2.5 * math.sin(t * 8))
    elif t < T_QR:
        o = ease((t - T_QR + .12) / .12); f = pop((t - T_FAN) / .3) if t > T_FAN else 0; k = pop((t - T_PDF) / .28) * (1 - o)
        for sx in (-1, 1): put(fr, PDF, 540 + sx * 285 * f, y + 14 * f, k * .84 * min(1, f * 3) if f else 0, -9 * sx * f)
        put(fr, PDF, 540, y, k * (1 + .02 * math.sin(t * 8)), 2.5 * math.sin(t * 6))
    elif t < T_PH:
        u = t - T_QR; put(fr, QR, 540, y, pop(u / .28) * (1 + .03 * math.sin(t * 10)), 3 * math.sin(t * 8))
    elif t < T_LOG:
        u = t - T_PH; m = ease(u / .16); put(fr, QR, 540 - 170 * m, y, 1 - .22 * m, 3 * math.sin(t * 8)); s = (u * 1.7) % 2; s = s if s < 1 else 2 - s; put(fr, PH[int(s * 11.99)], 540 + 190 * m + 500 * (1 - m), y, .98, -5)
    else:
        u = t - T_LOG; sh = 10 * math.exp(-u * 7) * math.sin(u * 60); n = int(max(0, min(8, (u - .3) / .09))); put(fr, LOGIN[n], 540 + sh, y, 1.05 * pop(u / .28))
        if u > 1.05: v = u - 1.05; put(fr, STAMP, 610, y + 66, 2.2 - 1.2 * ease(v / .1) if v < .1 else 1 + .05 * math.exp(-v * 9), 11, min(1, v / .05))
def frame(i):
    t = i / FPS; z = 1 + .035 * (t / TOTAL)
    if t < NEWS: z += .03 * ease(t / NEWS)
    if 0 <= t - HOOKB < .3: z += .05 * (1 - (t - HOOKB) / .3)
    fr = BG.copy()
    glows(fr, t); draw_face(fr, t, i); icons(fr, t); dx = dy = 0
    if 0 <= t - HOOKB < .35: a = 22 * (1 - (t - HOOKB) / .35); dx, dy = a * math.sin(t * 95), a * math.cos(t * 80)
    w, h = W / z, H / z; cx, cy = 540, 1000; l = min(max(0, cx - w / 2 + dx), W - w); tp = min(max(0, cy - h * cy / H + dy), H - h); fr = fr.resize((W, H), Image.BICUBIC, (l, tp, l + w, tp + h))      # 배경·얼굴·아이콘을 함께 당김
    if 0 <= t - HOOKB < .1: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(190 * (1 - (t - HOOKB) / .1)))))
    by = 120; put(fr, BAND, W / 2, by + 64)
    for a, b, im in CAPS:
        if a <= t < b: put(fr, im, 540, CAP_Y + 85, (.82 + .18 * pop((t - a) / .16)) if t - a < .16 and a > 0 else 1)
    if t >= T_LOG: put(fr, SRC, 540, CAP_Y + 205, 1, 0, ease((t - T_LOG) / .15))
    return fr.convert("RGB")
# ---- 소리 ----
def mix():
    r = np.random.default_rng(3); n = len(VO); o = np.zeros(n); X = lambda d: np.arange(int(d * SR)) / SR
    def add(q, s, a): i = max(0, int(q * SR)); s = s[:n - i]; o[i:i + len(s)] += s * a
    def bp(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F, len(x))
    nm = lambda x: x / (np.abs(x).max() + 1e-9); nz = lambda d: r.standard_normal(int(d * SR))
    ton = lambda f, d, k: np.sin(2 * np.pi * f * X(d)) * np.exp(-X(d) * k) * np.minimum(1, X(d) / .003)
    sw = lambda d: nm(bp(nz(d), 500, 6000) * np.sin(np.pi * X(d) / d) ** 2)
    def sl(a, b, d, k): x = X(d); return np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-x * 18)) / SR) * np.exp(-x * k) * np.minimum(1, x / .002)
    def boom(): return nm(np.tanh(2.5 * sl(190, 42, 1.1, 4)) + .8 * bp(nz(1.1), 60, 3500) * np.exp(-X(1.1) * 11))
    popn = sl(280, 900, .13, 26); add(0, popn, .22); add(.02, ton(1320, .4, 9) + .6 * ton(1980, .4, 11), .07)
    for q in (.62, .72, .81, .89, .95): add(q, ton(1500, .04, 60), .08)
    x = X(.35); add(HOOKB - .35, nm(bp(nz(.35), 700, 8000)) * (x / .35) ** 2.5, .2); add(HOOKB, boom(), .62); add(HOOKB + .05, nm(np.sign(ton(155, .45, 5)) * np.exp(-X(.45) * 6)), .05)
    for f in (740, 988): add(NEWS - .02 + (.09 if f > 800 else 0), ton(f, .5, 8), .10)
    add(NEWS, sl(160, 60, .4, 10), .3)
    for q in (T_PDF, T_FAN, T_QR): add(q - .05, sw(.2), .1); add(q, popn, .16)
    add(T_FAN + .08, popn, .12); add(T_PH - .03, sw(.22), .13); add(T_PH + .5, ton(1900, .1, 25), .11); add(T_PH + .62, ton(1900, .14, 18), .11)
    x = X(.32); add(T_LOG, np.tanh(4 * np.sin(2 * np.pi * 196 * x)) * np.exp(-x * 7), .085); add(T_LOG, sl(170, 55, .4, 9), .28)
    for i in range(8): add(T_LOG + .39 + i * .09, bp(nz(.03), 1500, 6000) * np.exp(-X(.03) * 140), .035)
    add(T_LOG + 1.12, boom(), .3)
    bg = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(UP, C.get("bgm", "mixkit-a-very-happy-christmas-897.mp3")), "-t", str(TOTAL - NEWS), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    bg = np.frombuffer(bg, np.float32).astype(float); bg *= .11 / np.sqrt(np.mean(bg ** 2)) * 10 ** (-14 / 20); k = int(.6 * SR); bg[-k:] *= np.linspace(1, 0, k); add(NEWS, bg, 1); return VO + o
def measure(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
    return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2]
    if m in ("preview", "sheet"):
        ts = [float(x) for x in (a if m == "preview" else sys.argv[3]).split(",")]; sh = Image.new("RGB", (4 * 540, -(-len(ts) // 4) * 960), "white")
        for j, t in enumerate(ts):
            f = frame(min(NF - 1, round(t * FPS))); 
            if m == "preview": f.save(os.path.join(H_, "preview", f"t{t:05.2f}.jpg"), quality=90)
            f = f.resize((540, 960), Image.LANCZOS); ImageDraw.Draw(f).text((12, 8), f"{t:g}s", (0, 0, 0), font(34), stroke_width=4, stroke_fill="white"); sh.paste(f, (j % 4 * 540, j // 4 * 960))
        sh.save(os.path.join(H_, "preview", "sheet.jpg") if m == "preview" else os.path.join(H_, "final", a), quality=88)
    elif m == "make":
        wav, vid, out = os.path.join(B, "mix.wav"), os.path.join(B, "v.mp4"), os.path.join(H_, "final", a); sf.write(wav, mix(), SR, subtype="FLOAT")
        N = 5; ed = [round(NF * j / N) for j in range(N + 1)]                    # 5구간 동시에
        ps = [subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(H_, "run.py"), "build.py", "part", str(j), str(ed[j]), str(ed[j + 1])]) for j in range(N)]
        assert not any([p.wait() for p in ps]); open(os.path.join(B, "l.txt"), "w").write("".join(f"file 'p{j}.mp4'\n" for j in range(N)))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(B, "l.txt"), "-c", "copy", vid], check=True); g = 0.
        for _ in range(5):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-c:v", "copy", "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=60,aresample=48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True)
            I, P = measure(out); 
            if abs(I + 15) < .15: break
            g += -15 - I
        ch = sum(x != y for x, y in zip(MO, MO[1:])); print(f"{out}\n길이 {TOTAL:.2f}초 / {I} LUFS / 최대 {P} dBTP / 입 모양 바뀜 1초 최대 {max(sum(MO[j] != MO[j + 1] for j in range(q, min(NF - 1, q + 30))) for q in range(NF - 30))}번")
    elif m == "part":
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-threads", "3", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", os.path.join(B, f"p{a}.mp4")], stdin=subprocess.PIPE)
        for i in range(int(sys.argv[3]), int(sys.argv[4])): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); sys.exit(p.wait())

# -*- coding: utf-8 -*-
"""1224-03 자석장난감 옛날 TV 뉴스 공통: 비디오테이프 효과, 자막기 글자, 말 자막, 합성 소리, 합치기 (소리·합치기는 1224-02 core.py 복사)"""
import os, sys, json, math, subprocess
from functools import lru_cache
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
from scipy.signal import resample_poly
H_ = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(os.path.dirname(H_)); B = os.path.join(H_, "_build"); FIN = os.path.join(os.path.dirname(H_), "final")
W, H, FPS, SR = 1080, 1920, 30, 48000; w, h = 720, 1280                # w,h = 테이프 화면을 만드는 크기
S = json.load(open(os.path.join(H_, "script.json"), encoding="utf-8")); T = json.load(open(os.path.join(H_, "timeline.json"), encoding="utf-8")); LN = T["lines"]; TOTAL = 39.8; NF = round(TOTAL * FPS)
YEL = (255, 222, 40)
def cap(l, c, e=1): return LN[l]["caps"][c][e]
ST = [0.] + [round(round((l["start"] - .06) * FPS) / FPS, 4) for l in LN[1:]] + [TOTAL]
ease = lambda x: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., x))); sin, cos, pi = math.sin, math.cos, math.pi
@lru_cache(None)
def font(s): return ImageFont.truetype(os.path.join(UP, "fonts", "Inter-ExtraBold.otf"), int(s))
@lru_cache(None)
def vt(s): return ImageFont.truetype(os.path.join(H_, "fonts", "VT323-Regular.ttf"), int(s))
# ---------------- 목소리: 옛 TV 스피커 ----------------
TC = round(cap(7, 0) - .06, 3); TW = .75                                # 이때부터 TW초 동안 테이프 화질이 걷힘
def voice():
    o = np.zeros(int(TOTAL * SR)); p = o.copy()
    for l in LN:
        a, r = sf.read(os.path.join(B, f"l{l['i']}.wav")); a = resample_poly(a, SR // r, 1); F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); i = int(l["start"] * SR)
        g = 1 / (1 + (260 / np.maximum(f, 1)) ** 4) / (1 + (f / 4000) ** 6); b = np.fft.irfft(F * (g * .92 + .08), len(a)); b = np.tanh(b / (np.abs(b).max() + 1e-9) * 1.6) * .5; k = np.abs(a).max() + 1e-9; a = np.tanh(a / k * 1.3) * .5
        n = len(o) - i; o[i:i + len(b)] += b[:n]; p[i:i + len(a)] += a[:n]
    m = np.clip((np.arange(len(o)) / SR - TC) / TW, 0, 1); return o * (1 - m) + p * m
VO = voice()
# ---------------- 비디오테이프 화면 (w x h, 0~1) ----------------
Y_, X_ = np.mgrid[0:h, 0:w].astype(np.float32)
VIG = np.clip(1.10 - .42 * (((X_ / w - .5) * 1.25) ** 2 + ((Y_ / h - .5) * 1.25) ** 2) * 1.6, 0, 1)[..., None]
def rgb2yiq(a): return a @ np.array([[.299, .596, .211], [.587, -.274, -.523], [.114, -.322, .312]], np.float32)
def yiq2rgb(a): return a @ np.array([[1, 1, 1], [.956, -.272, -1.106], [.621, -.647, 1.703]], np.float32)
def vhs(im, t, i, cuts, rough=0.):
    """im: PIL 720x1280 → 1080x1920 PIL. cuts=지직거리는 때 [(시작, 길이)]"""
    r = np.random.default_rng(1000 + i); a = np.asarray(im.convert("RGB"), np.float32) / 255; q = rgb2yiq(a)
    for c in (1, 2): q[..., c] = np.roll(nd.uniform_filter1d(nd.uniform_filter1d(q[..., c], 13, 1), 9, 1), 4, 1) * .86                   # 색이 옆으로 번짐
    y = q[..., 0]; y = nd.uniform_filter1d(y, 3, 1); y = y + .45 * (y - nd.uniform_filter1d(y, 7, 1)); y = .045 + y * .93                # 윤곽 번짐 + 검정이 뜸
    y += nd.uniform_filter1d(r.standard_normal((h, w)).astype(np.float32), 3, 1) * (.022 + .03 * rough); q[..., 0] = y
    ly = int((t * 95) % (h * 1.9)) - 60                                  # 아래로 천천히 흐르는 가는 테이프 줄
    for k, th in ((0, 2), (9, 1)):
        if 0 <= ly + k < h - 3: m = nd.uniform_filter1d((r.random(w) > .72).astype(np.float32), 9); q[ly + k:ly + k + th, :, 0] += m * .30
    q[h - 9:, :, 0] = q[h - 9:, :, 0] * .5 + r.random((9, w)) * .3
    for t0, d in cuts:                                                   # 컷이 바뀔 때만: 얇은 띠가 옆으로 밀리고 잡음
        if t0 <= t < t0 + d:
            e = sin(pi * min(1, (t - t0 + .02) / d)) ** .5
            for _ in range(7):
                b0 = int(r.random() * h); bh = int(10 + r.random() * 60); dx = int((r.random() - .5) * 120 * e); q[b0:b0 + bh] = np.roll(q[b0:b0 + bh], dx, 1); q[b0:b0 + bh, :, 0] += (r.random((min(bh, h - b0), 1)) > .6) * r.random((min(bh, h - b0), w)) * .55 * e; q[b0:b0 + bh, :, 1:] *= .4
    o = yiq2rgb(q); o = o * np.array([1.045, 1.0, .90], np.float32) + np.array([.012, .006, 0], np.float32)
    o = (np.clip(o * VIG, 0, 1) * 255).astype(np.uint8); o = np.asarray(Image.fromarray(o).resize((W, H), Image.BICUBIC)).astype(np.uint16)
    o[1::4] = o[1::4] * 215 >> 8; o[2::4] = o[2::4] * 228 >> 8; return Image.fromarray(np.where(CORNER, o, 6).astype(np.uint8))        # 주사선 + 둥근 모서리
def corner():
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], 74, 255); return (np.asarray(m) > 127)[..., None]
CORNER = corner()
def static(i, k=1.): r = np.random.default_rng(i); n = r.random((h // 2, w // 2)) ** 1.6 * k; return Image.fromarray((n * 235).astype(np.uint8)).resize((w, h), Image.BILINEAR).convert("RGB")
# ---------------- 자막기 글자 (테이프 화면에 함께 찍힘) ----------------
def tx(d, x, y, s, size, c=(245, 245, 235), an="lt", sh=4):
    f = vt(size); d.text((x + sh, y + sh), s, (0, 0, 0), f, an, stroke_width=2, stroke_fill=(0, 0, 0)); d.text((x, y), s, c, f, an)
def fit(s, mx, size):
    while vt(size).getlength(s) > mx: size -= 2
    return size
def hud(im, t):
    d = ImageDraw.Draw(im); d.rectangle([92, 74, 628, 176], (0, 0, 0)); d.rectangle([86, 68, 622, 170], (150, 14, 18)); d.rectangle([92, 74, 616, 164], None, (240, 232, 205), 3); tx(d, 354, 118, "MUST KNOW", 124, (250, 244, 214), "mm", 5)
    if int(t * 1.0) % 2 == 0 or t < 1: d.polygon([(148, 1003), (148, 1027), (168, 1015)], (245, 245, 235))
    tx(d, 60, 996, "PLAY", 44, sh=3); tx(d, 182, 996, "DEC 24 2026", 44, sh=3)
@lru_cache(None)
def tag(s, size=30):
    f = font(size); im = Image.new("RGBA", (int(f.getlength(s)) + 28, size + 18), (0, 0, 0, 150)); ImageDraw.Draw(im).text((14, im.height / 2), s, (255, 255, 255), f, "lm"); return im
# ---------------- 말 자막: 효과 없이 또렷하게 ----------------
@lru_cache(None)
def subim(s):
    size = 86; P = [(p, j % 2) for j, p in enumerate(s.split("*")) if p]; full = s.replace("*", "")
    while font(size).getlength(full) > 930: size -= 2
    f = font(size); im = Image.new("RGBA", (W, 170), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, 170), (0, 0, 0, 0)); x0 = (W - f.getlength(full)) / 2
    for dr, dy, k in ((ImageDraw.Draw(sh), 6, 0), (ImageDraw.Draw(im), 0, 1)):
        x = x0
        for p, y in P: dr.text((x, 85 + dy), p, ((YEL if y else (255, 255, 255)) if k else (0, 0, 0)), f, "lm", stroke_width=8 if k else 12, stroke_fill=(0, 0, 0)); x += f.getlength(p)
    sh = sh.filter(ImageFilter.GaussianBlur(4)); sh.alpha_composite(im); return sh
def subs(im, t, y=1330):
    for l in LN:
        for c, a, b in l["caps"]:
            if a - .02 <= t < b + .06:
                u = min(1, (t - a + .02) / .09); q = subim(c); k = .9 + .1 * ease(u); q = q if k > .995 else q.resize((int(W * k), int(170 * k)), Image.BICUBIC); out = q
                last = (out, ((W - out.width) // 2, y - out.height // 2))
    try: im.paste(last[0], last[1], last[0])
    except UnboundLocalError: pass
# ---------------- 선명한 2026년 화면 ----------------
def clean(im):
    im = im.convert("RGB"); im = im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS); return im.point(lambda v: min(255, int(v * 1.06 + 3)))
def ct(d, x, y, s, size, c=(255, 255, 255), an="mm"): d.text((x, y), s, c, font(size), an)
@lru_cache(None)
def hud2():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([129, 102, 933, 256], 22, (214, 20, 30)); ct(d, 531, 179, "MUST KNOW", 112)
    d.rounded_rectangle([90, 1478, 392, 1538], 14, (10, 16, 30, 190)); ct(d, 241, 1508, "DEC 24, 2026", 36); return im
@lru_cache(None)
def head2(n, a):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([90, 336, 990, 486], 22, (255, 255, 255)); d.rounded_rectangle([90, 336, 240, 486], 22, (214, 20, 30)); d.rectangle([200, 336, 240, 486], (214, 20, 30)); ct(d, 165, 411, n, 104); s = 84
    while font(s).getlength(a) > 690: s -= 2
    ct(d, 615, 411, a, s, (14, 18, 30)); return im
# ---------------- 휴대폰 화면 (코드로 그려 얹음) ----------------
Q = dict(phone=[(228, 440), (557, 440), (557, 1147), (228, 1147)], search=[(199, 402), (568, 402), (568, 1183), (199, 1183)], pov=[(218, 819), (567.5, 819), (567.5, 1558), (218, 1558)], room=[(516, 955), (661.5, 946), (699, 1267.5), (553.5, 1281)])
@lru_cache(None)
def lock():
    im = Image.fromarray((np.linspace(0, 1, 1420)[:, None, None] * np.array([18, 10, 60]) + np.array([8, 22, 54]) + np.zeros((1420, 660, 3))).astype(np.uint8)); d = ImageDraw.Draw(im); ct(d, 330, 330, "8:57", 210); ct(d, 330, 500, "Thursday,", 78); ct(d, 330, 592, "December 24", 88, YEL); ct(d, 330, 692, "2026", 96, YEL); return im
def web(u):
    im = Image.new("RGB", (660, 1400), (250, 251, 253)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 660, 200], (232, 236, 243)); d.rounded_rectangle([36, 100, 624, 176], 38, (255, 255, 255)); ct(d, 330, 138, "CPSC.GOV/RECALLS", 46, (20, 60, 130)); ct(d, 40, 270, "Search recalls", 58, (20, 26, 40), "lm")
    q = "magnetic balls"; n = int(max(0, min(1, u / .75)) * len(q)); d.rounded_rectangle([36, 330, 624, 430], 18, (255, 255, 255), (20, 60, 130), 5); ct(d, 62, 380, q[:n] + ("|" if n < len(q) else ""), 52, (20, 26, 40), "lm")
    v = ease((u - .95) / .25)
    if v > 0:
        y = int(480 + 60 * (1 - v)); d.rounded_rectangle([36, y, 624, y + 470], 26, (255, 255, 255), (214, 20, 30), 8); d.rounded_rectangle([64, y + 30, 330, y + 100], 14, (214, 20, 30)); ct(d, 197, y + 65, "RECALL", 50)
        for i in range(8): x_, y_ = 385 + (i % 4) * 56, y + 40 + (i // 4) * 56; d.ellipse([x_ - 24, y_ - 24, x_ + 24, y_ + 24], (112, 70, 170))
        for k, (s, z, c) in enumerate((("Magnetic", 66, (20, 26, 40)), ("fidget balls", 66, (20, 26, 40)), ("About 6,979 sets", 52, (214, 20, 30)), ("No. 27-124", 44, (90, 98, 115)))): ct(d, 64, y + 170 + k * 78, s, z, c, "lm")
    return im
@lru_cache(None)
def todo(n):
    im = Image.new("RGB", (660, 1395), (12, 20, 44)); d = ImageDraw.Draw(im); ct(d, 330, 132, "DO THIS TONIGHT", 62, YEL)
    for i, (a, b) in enumerate((("Search", "every toy"), ("Take magnet", "balls away"), ("Swallowed one?", "Go to the ER"))[:n]): y = 190 + i * 178; d.rounded_rectangle([24, y, 636, y + 162], 24, (255, 255, 255)); d.ellipse([44, y + 34, 138, y + 128], (214, 20, 30)); ct(d, 91, y + 81, str(i + 1), 66); ct(d, 160, y + 50, a, 56, (14, 18, 30), "lm"); ct(d, 160, y + 114, b, 56, (14, 18, 30), "lm")
    return im
@lru_cache(None)
def smask(n, sz):                                                      # 유리 부분만 (검은 테두리·노치 제외)
    a = np.asarray(Image.open(os.path.join(H_, "그림", n + ".png")).convert("RGB")).astype(int); p = Q[n]; m = Image.new("L", (768, 1360), 0); ImageDraw.Draw(m).polygon([(x + dx * 3, y + dy * 3) for (x, y), (dx, dy) in zip(p, ((-1, -1), (1, -1), (1, 1), (-1, 1)))], 255)
    k = nd.binary_closing((a[..., 2] > (38 if n == "phone" else 130)) & (np.asarray(m) > 127), iterations=4); k = nd.binary_dilation(k, iterations=2) if n == "pov" else k; k[-6:] |= k[-7]; hole = k if n != "room" else nd.binary_fill_holes(k); return Image.fromarray((nd.gaussian_filter(hole.astype(float), .8) * 255).astype(np.uint8)).resize(sz, Image.LANCZOS)
def onscreen(im, n, scr, on=1.):
    s = im.width / 768; dst = [(x * s, y * s) for x, y in Q[n]]; src = [(0, 0), (scr.width, 0), scr.size, (0, scr.height)]; A = []
    for (x, y), (u, v) in zip(dst, src): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    k = np.linalg.solve(np.array(A, float), np.array([q for p in src for q in p], float)); q = scr.resize(scr.size).transform(im.size, Image.PERSPECTIVE, k, Image.BICUBIC, fillcolor=scr.getpixel((5, 5)))
    if on < 1: q = Image.blend(Image.new("RGB", im.size, (5, 6, 10)), q, on)
    return Image.composite(q, im, smask(n, im.size))
# ---------------- 클립 ----------------
J = json.load(open(os.path.join(H_, "cuts.json"), encoding="utf-8"))
@lru_cache(None)
def frames_(n):
    c = J["clips"][n]; src = os.path.join(H_, "후보v2", c["file"] + ".mp4"); k = os.path.join(B, "k_%s_%d.mp4" % (c["file"], c.get("fast", 0)))
    if not os.path.exists(src): return [pic(c["img"]).tobytes()] * 40                 # 클립이 아직 없으면 그림으로 미리보기
    if not os.path.exists(k): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", ("fps=30" if c.get("fast") else "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1") + ",scale=720:1280:force_original_aspect_ratio=increase:flags=lanczos,crop=720:1280", "-c:v", "libx264", "-crf", "12", "-preset", "fast", k], check=True)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", k, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; z = w * h * 3; return [r[i:i + z] for i in range(0, len(r), z)]
def clip(n, u):                                                        # u초째. hold=끝에서 멈춤, 아니면 되돌아감
    F = frames_(n); c = J["clips"][n]; m = len(F); k = max(0, round((u - c.get("at", 0)) * 30 * c.get("rate", 1)))
    if c.get("hold"): k = min(k, m - 1)
    else: k %= 2 * m - 2; k = k if k < m else 2 * m - 2 - k
    return Image.frombytes("RGB", (w, h), F[k])
@lru_cache(None)
def pic(n): return Image.open(os.path.join(H_, "그림", n + ".png")).convert("RGB").resize((w, h), Image.LANCZOS)
def zoom(im, z, cx=.5, cy=.5):
    if z <= 1.0005: return im
    w, h = im.size; a, b = w / z, h / z; x, y = min(max(cx * w - a / 2, 0), w - a), min(max(cy * h - b / 2, 0), h - b); return im.transform((w, h), Image.AFFINE, (1 / z, 0, x, 0, 1 / z, y), Image.BICUBIC)
# ---------------- 소리 ----------------
class Snd:
    def __init__(s, seed=7): s.r = np.random.default_rng(seed); s.o = np.zeros(int(TOTAL * SR))
    def add(s, q, x, a): i = max(0, int(q * SR)); x = x[:max(0, len(s.o) - i)]; s.o[i:i + len(x)] += x * a
    X = staticmethod(lambda d: np.arange(int(d * SR)) / SR); nm = staticmethod(lambda x: x / (np.abs(x).max() + 1e-9))
    def nz(s, d): return s.r.standard_normal(int(d * SR))
    def bp(s, x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F, len(x))
    def ton(s, f, d, k): x = s.X(d); return np.sin(2 * pi * f * x) * np.exp(-x * k) * np.minimum(1, x / .003)
    def sl(s, a, b, d, k): x = s.X(d); return np.sin(2 * pi * np.cumsum(b + (a - b) * np.exp(-x * 18)) / SR) * np.exp(-x * k) * np.minimum(1, x / .002)
    def swish(s, d=.3): return s.nm(s.bp(s.nz(d), 500, 7500) * np.sin(pi * s.X(d) / d) ** 2)
    def popn(s): return s.sl(280, 900, .13, 26)
    def boom(s): return s.nm(np.tanh(2.5 * s.sl(190, 45, .8, 5)) + .7 * s.bp(s.nz(.8), 60, 3000) * np.exp(-s.X(.8) * 13))
    def clack(s): x = s.X(.12); return s.nm(s.bp(s.nz(.12), 1800, 9000) * np.exp(-x * 90) + .8 * s.ton(2350, .12, 45) + .6 * s.ton(3610, .12, 60) + .5 * s.ton(640, .12, 50))
    def tick(s, f=2100): return s.ton(f, .05, 110)
    def beep(s, f=880, d=.12): x = s.X(d); return np.sign(np.sin(2 * pi * f * x)) * .5 * np.minimum(1, np.minimum(x, d - x) / .005) + .5 * np.sin(2 * pi * f * x)
    def zipp(s, d=.3): x = s.X(d); return s.nm(s.bp(s.nz(d), 1500, 8000) * (.4 + .6 * (np.sin(2 * pi * (60 + 120 * x / d) * x) > 0)) * np.sin(pi * x / d) ** .6)
    def rip(s, d=.35): x = s.X(d); return s.nm(s.bp(s.nz(d), 900, 11000) * np.exp(-x * 9) * (.6 + .4 * np.sin(2 * pi * 90 * x)))
    def brass(s, fs, d, k=3.):
        x = s.X(d); o = np.zeros(len(x))
        for f in fs:
            for dt in (-.004, .004): o += sum(np.sin(2 * pi * f * (1 + dt) * n * x) / n * np.exp(-x * n * .8) for n in range(1, 9))
        return s.nm(o * np.exp(-x * k) * np.minimum(1, x / .012))
    def sting(s, q, a):                                                # 뉴스 시작음
        for j, (dt, fs) in enumerate(((0, (147, 220, 294)), (.16, (147, 220, 294)), (.32, (175, 262, 349)), (.52, (196, 294, 392)))): s.add(q + dt, s.brass(fs, .9 if j == 3 else .22, 3 if j == 3 else 9), a); s.add(q + dt, s.sl(120, 60, .3, 14), a * .8)
    def bed(s, a, t0, t1, bpm=126):                                    # 낮은 긴장 박자
        b = 60 / bpm; n = int((t1 - t0) / (b / 2)); roots = (73.4, 73.4, 58.3, 65.4)
        for i in range(n):
            q = t0 + i * b / 2; r = roots[(i // 16) % 4]; x = s.X(b / 2 * .92); s.add(q, np.tanh(2 * np.sin(2 * pi * r * x)) * np.exp(-x * 7) * np.minimum(1, x / .004), a * (.9 if i % 2 == 0 else .55)); s.add(q, s.bp(s.nz(.04), 6000, 14000) * np.exp(-s.X(.04) * 120), a * .10)
            if i % 4 == 0: s.add(q, s.sl(130, 48, .22, 16), a * 1.1)
            if i % 16 == 0: x = s.X(b * 8); s.add(q, sum(np.sin(2 * pi * r * m * x + m) for m in (2, 3, 4.0)) / 3 * np.minimum(1, x / .4) * np.minimum(1, (b * 8 - x) / .4), a * .28)
            if i % 8 == 6: s.add(q, s.ton(1175, .3, 14), a * .16)
def measure(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
    return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])
def main(frame, mix, ep, N=12):
    m = sys.argv[1]; me = os.path.basename(sys.modules["__main__"].__spec__.origin) if False else S.get("main", "build.py")
    if m == "sheet":                                                    # sheet 이름 t,t,.. 칸수 너비
        ts = [float(x) for x in sys.argv[3].split(",")]; c = int(sys.argv[4]) if len(sys.argv) > 4 else 4; wd = int(sys.argv[5]) if len(sys.argv) > 5 else 480; hh = round(wd * H / W); sh = Image.new("RGB", (c * wd, -(-len(ts) // c) * hh))
        for j, t in enumerate(ts): f = frame(min(NF - 1, round(t * FPS))).convert("RGB").resize((wd, hh), Image.LANCZOS); ImageDraw.Draw(f).text((8, 6), f"{t:.2f}", (255, 255, 255), font(24), stroke_width=4, stroke_fill=(0, 0, 0)); sh.paste(f, (j % c * wd, j // c * hh))
        sh.save(os.path.join(H_, "preview", sys.argv[2]), quality=88)
    elif m == "part":
        a = sys.argv[2]; p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-threads", "2", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", os.path.join(B, f"p{a}.mp4")], stdin=subprocess.PIPE)
        for i in range(int(sys.argv[3]), int(sys.argv[4])): p.stdin.write(frame(i).convert("RGB").tobytes())
        p.stdin.close(); sys.exit(p.wait())
    elif m in ("make", "audio"):
        wav, vid, out = os.path.join(B, "mix.wav"), os.path.join(B, "v.mp4"), os.path.join(FIN, ep + "_final_v2.mp4"); sf.write(wav, VO + mix(), SR, subtype="FLOAT")
        if m == "make":
            ed = [round(NF * j / N) for j in range(N + 1)]; ps = [subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(H_, "run.py"), "build.py", "part", str(j), str(ed[j]), str(ed[j + 1])]) for j in range(N)]; assert not any([p.wait() for p in ps])
            open(os.path.join(B, "l.txt"), "w").write("".join(f"file 'p{j}.mp4'\n" for j in range(N))); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(B, "l.txt"), "-c", "copy", vid], check=True)
        g = 0.
        for _ in range(6):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-c:v", "copy", "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.80:level=false:attack=3:release=60,aresample=48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True); I, P = measure(out)
            if abs(I + 15) < .15: break
            g += -15 - I
        mob = os.path.join(FIN, ep + "_mobile_v2.mp4"); br = int(6.4e6 * 8 / TOTAL / 1000) - 128
        for q in (1, 2): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-b:v", f"{br}k", "-pass", str(q), "-passlogfile", os.path.join(B, "2p"), "-pix_fmt", "yuv420p", *(["-an", "-f", "null", "NUL"] if q == 1 else ["-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", mob])], check=True)
        print(f"{out}\n길이 {TOTAL:.2f}초 / {I} LUFS / 최대 {P} dBTP / {os.path.getsize(out)/1e6:.1f}MB / 휴대폰용 {os.path.getsize(mob)/1e6:.1f}MB")

# -*- coding: utf-8 -*-
"""뉴스 화면 공통: 그림 얹기, 목소리, 뉴스 띠·이름표·흐르는 자막·말 자막·전환, 합성 소리, 합치기 (로아메이플 build2.py 에서 가져온 부분 + 뉴스 부분)"""
import os, sys, json, math, subprocess
from functools import lru_cache
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(os.path.dirname(H_)); B = os.path.join(H_, "_build"); FIN = os.path.join(os.path.dirname(H_), "final")
W, H, FPS, SR = 1080, 1920, 30, 48000
S = json.load(open(os.path.join(H_, "script.json"), encoding="utf-8")); T = json.load(open(os.path.join(H_, "timeline.json"), encoding="utf-8")); TOTAL = T["total"]; LN = T["lines"]; NF = round(TOTAL * FPS)
YEL, INK, RED, NAVY = (255, 222, 40), (18, 20, 28), (222, 22, 32), (9, 20, 48)
def cap(l, c, e=1): return LN[l]["caps"][c][e]
ST = [0.] + [round(round((l["start"] - .10) * FPS) / FPS, 4) for l in LN[1:]] + [TOTAL]
ease = lambda x: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., x)))
sin, cos, pi = math.sin, math.cos, math.pi
def pop(u): u = max(0., min(1., u)); return 1 - math.exp(-6 * u) * cos(9 * u)
# ---------------- 그림 얹기: src → 화면 변환행렬 M ----------------
def mat(x=0, y=0, ang=0, sx=1, sy=1, px=0, py=0):                    # (px,py)를 (x,y)로, 그 점을 축으로 돌리고 늘림
    a = math.radians(ang); c, s = cos(a), sin(a); return np.array([[c * sx, -s * sy, x - c * sx * px + s * sy * py], [s * sx, c * sy, y - s * sx * px - c * sy * py], [0, 0, 1.]])
MIP = {}
def mip(k, im, s):
    q = 1. if s >= .95 else max(.05, 1.18 ** math.ceil(math.log(s) / math.log(1.18)));
    if q >= .99: return im, 1.
    if (k, q) not in MIP:
        if len(MIP) > 260: MIP.clear()
        MIP[k, q] = im.convert("RGBa").resize((max(1, round(im.width * q)), max(1, round(im.height * q))), Image.LANCZOS).convert("RGBA")
    return MIP[k, q], q
def blit(fr, k, im, M, a=1.):
    s = math.sqrt(abs(np.linalg.det(M[:2, :2])));
    if s < .01 or a <= .01: return
    im, q = mip(k, im, s); qx, qy = im.width, im.height; M = M @ np.diag([1 / q, 1 / q, 1])
    c = M @ np.array([[0, qx, qx, 0], [0, 0, qy, qy], [1, 1, 1, 1.]]); x0, y0 = max(0, math.floor(c[0].min())), max(0, math.floor(c[1].min())); x1, y1 = min(fr.width, math.ceil(c[0].max())), min(fr.height, math.ceil(c[1].max()))
    if x1 <= x0 or y1 <= y0: return
    I = np.linalg.inv(M @ np.eye(3)) @ np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.]])
    o = im.transform((x1 - x0, y1 - y0), Image.AFFINE, tuple(I[:2].ravel()), Image.BICUBIC)
    if a < 1: o.putalpha(o.getchannel("A").point(lambda v: int(v * a)))
    fr.alpha_composite(o, (x0, y0))
@lru_cache(None)
def font(s): return ImageFont.truetype(os.path.join(UP, "fonts", "Inter-ExtraBold.otf"), int(s))
@lru_cache(None)
def fontb(s): return ImageFont.truetype(os.path.join(UP, "fonts", "Inter-Bold.otf"), int(s))
def fitsize(t, w, s=140):
    while font(s).getlength(t) > w: s -= 1
    return s
def outline(im, r=13):
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(r * .7)).point(lambda v: max(0, min(255, (v - 14) * 10))); o = Image.new("RGBA", im.size, (255, 255, 255, 0)); o.putalpha(a); o.alpha_composite(im); return o
# ---------------- 음성·입 ----------------
def up2(s): return np.fft.irfft(np.pad(np.fft.rfft(s), (0, len(s) // 2)), 2 * len(s)) * 2
def voice():
    v = np.zeros(int(TOTAL * SR))
    for l in LN:
        s, sr = sf.read(os.path.join(B, f"l{l['i']}.wav")); assert sr == 24000; s = s[:len(s) // 2 * 2]; s = up2(s); s *= .11 / np.sqrt(np.mean(s ** 2)); i = int(l["start"] * SR); s = s[:len(v) - i]; v[i:i + len(s)] += s
    return v
VO = voice(); ENVL = np.array([np.sqrt(np.mean(VO[max(0, int((i - .3) * SR / FPS)):int((i + 1.3) * SR / FPS)] ** 2) + 1e-12) for i in range(NF)])
def mouths():                                                        # 0 닫힘 … 3 크게, 4프레임마다 바뀜(초당 7.5번)
    o, cur, held = [], 0, 9
    for i, e in enumerate(ENVL):
        w = 0 if e < .025 else 1 if e < .075 else 2 if e < .135 else 3
        if held >= 4:
            if w == cur and w: w = {1: 2, 2: 1, 3: 2}[w]
            if w != cur: cur, held = w, 0
        elif w == 0 and cur and held >= 3: cur, held = 0, 0
        held += 1; o.append(cur)
    return o
MO = mouths()

# ---------------- 글자·소품 ----------------
@lru_cache(None)
def ic(n): return Image.open(os.path.join(H_, "icons", n + ".png")).convert("RGBA")
def put(fr, M, k, im, x, y, s=1., ang=0., a=1.): blit(fr, k, im, M @ mat(x, y, ang, s, s, im.width / 2, im.height / 2), a)
I3 = np.eye(3)
def prop(fr, M, n, x, y, w, ang=0., a=1.): im = ic(n); put(fr, M, n, im, x, y, w / im.width, ang, a)
def wob(t, p=.7, a=4., ph=0.): return a * sin(2 * pi * t / p + ph)
def punch(t, t0, d=.16): u = (t - t0) / d; return 0. if u <= 0 else ease(u) if u < 1 else 1 + .06 * math.exp(-(u - 1) * 1.6) * sin((u - 1) * 2.4)
def shake(t, t0, a=14, d=.3): return a * (1 - (t - t0) / d) if 0 <= t - t0 < d else 0
def slamk(u): return .72 + .28 * pop(u / .26)                               # 톡 튀어나오기
def cam(z, x=540, y=960, sx=0, sy=0): return np.array([[z, 0, 540 - x * z + sx], [0, z, 960 - y * z + sy], [0, 0, 1.]])
def look(z, x=540, y=960, sh=0, t=0):
    hw, hh = 540 / z, 960 / z; x = min(max(x, hw - 26), 1106 - hw); y = min(max(y, hh - 46), 1966 - hh); return cam(z, x, y, sh * sin(t * 90), sh * cos(t * 77))
@lru_cache(None)
def word(t, s=120, c=(255, 255, 255), st=14, sc=(0, 0, 0)):
    f = font(s); w = int(f.getlength(t)); im = Image.new("RGBA", (w + 4 * st + 40, int(s * 1.35) + 2 * st), (0, 0, 0, 0)); ImageDraw.Draw(im).text((im.width / 2, im.height / 2), t, c, f, "mm", stroke_width=st, stroke_fill=sc); return im
def slam(fr, M, t, t0, txt, x, y, size=100, c=(255, 255, 255), st=14, sc=(0, 0, 0), ang=0., maxw=None):
    if t < t0: return
    if maxw: size = fitsize(txt, maxw, size)
    im = word(txt, size, c, st, sc); put(fr, M, (txt, size, c, st, sc), im, x, y, slamk(t - t0), ang, min(1, (t - t0) / .05 + .2))
@lru_cache(None)
def stamp(t, s=92, col=RED, bg=(255, 255, 255)):
    f = font(s); w = int(f.getlength(t)) + 80; im = Image.new("RGBA", (w, int(s * 1.7)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([4, 4, w - 4, im.height - 4], 20, bg, col, 12); d.text((w / 2, im.height / 2), t, col, f, "mm"); return im
def stampin(fr, M, t, t0, txt, x, y, s=92, ang=-7, col=RED, bg=(255, 255, 255)):
    if t >= t0: put(fr, M, ("st", txt, s, col), stamp(txt, s, col, bg), x, y, slamk(t - t0), ang, min(1, (t - t0) / .05 + .2))
@lru_cache(None)
def grad(w, h, c0, c1, r=0):
    y = np.linspace(0, 1, h)[:, None, None]; a = np.broadcast_to(np.array(c0) * (1 - y) + np.array(c1) * y, (h, w, 3)).astype(np.uint8); im = Image.fromarray(a).convert("RGBA")
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, 255); im.putalpha(m); return im
@lru_cache(None)
def pframe(w, h, title, col=RED):                                      # 자료창 틀 (위 제목 줄 포함)
    im = grad(w, h, (20, 44, 92), (6, 14, 36), 26).copy(); d = ImageDraw.Draw(im)
    if title: d.rounded_rectangle([0, 0, w - 1, 92], 26, col); d.rectangle([0, 50, w - 1, 92], col); d.text((w / 2, 47), title, (255, 255, 255), font(fitsize(title, w - 50, 54)), "mm")
    return im
def panel(w, h, title="", col=RED): return pframe(w, h, title, col).copy()
def edge(im, r=26, w=8):
    d = ImageDraw.Draw(im); d.rounded_rectangle([3, 3, im.width - 4, im.height - 4], r, None, (255, 255, 255), w); m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, 255); im.putalpha(Image.fromarray(np.minimum(np.asarray(m), np.asarray(im.getchannel("A")))) if False else m); return im
@lru_cache(None)
def shadow(w, h): im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([40, 40, w + 40, h + 40], 30, (0, 0, 0, 170)); return im.filter(ImageFilter.GaussianBlur(18))
def show(fr, M, im, x, y, t, t0, ang=0., s=1.):                        # 자료창 뿅
    k = s * (.75 + .25 * pop((t - t0) / .26)); a = min(1, max(0, (t - t0) / .06 + .15)); put(fr, M, ("sh", im.size), shadow(*im.size), x + 8, y + 14, k, ang, a); key = ("live", id(im), t); put(fr, M, key, im, x, y, k, ang, a); [MIP.pop(q) for q in list(MIP) if q[0] == key]
def ring(fr, M, x, y, r, col, a=1., w=12):
    if a <= .02 or r < 2: return
    n = int(2 * r + 2 * w + 6); im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse([w, w, n - w, n - w], None, col + (int(255 * a),), w); k = ("ring", r, a, t_()); put(fr, M, k, im, x, y); MIP.clear() if len(MIP) > 240 else None
_n = [0]
def t_(): _n[0] += 1; return _n[0]
CL8 = [(-1, -.87), (0, -.87), (1, -.87), (-.5, 0), (.5, 0), (-1, .87), (0, .87), (1, .87)]    # 공 8개가 붙은 모양(지름 단위)
def cluster(fr, M, x, y, d, t=0., hit=-9.):
    q = 1 + .10 * math.exp(-max(0, t - hit) * 9) * cos((t - hit) * 45) if t > hit else 1
    for i, (a, b) in enumerate(CL8): prop(fr, M, "ball", x + a * d * q, y + b * d * q, d * 1.03)
def flash(fr, t, t0, col=(255, 255, 255), d=.12, k=200):
    if 0 <= t - t0 < d: fr.alpha_composite(Image.new("RGBA", fr.size, col + (int(k * (1 - (t - t0) / d)),)))
@lru_cache(None)
def vig():
    y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; return np.clip((np.hypot(x * .95, y * .9) - .5) / .8, 0, 1) ** 1.2
def redalert(fr, t, k=1.):                                             # 가장자리 붉은 경고빛 (초당 1.25번, 부드럽게)
    a = vig() * 255 * k * (.55 + .25 * sin(2 * pi * 1.25 * t)); v = Image.new("RGBA", (W, H), (215, 0, 10, 255)); v.putalpha(Image.fromarray(a.astype(np.uint8))); fr.alpha_composite(v)
# ---------------- 뉴스 화면 ----------------
BH = 226; TY = 1452; TICK = "CPSC RECALL 27-124: ABOUT 6,979 MAGNETIC FIDGET BALL SETS   •   NO INJURIES REPORTED SO FAR   •   CHECK CPSC.GOV/RECALLS   •   IF SWALLOWED, GO TO THE ER   •   "
@lru_cache(None)
def band():
    im = grad(W, BH + 14, (236, 34, 42), (158, 6, 16)).copy(); d = ImageDraw.Draw(im); d.rectangle([0, BH, W, BH + 14], (255, 255, 255)); f = font(112); tx = "MUST KNOW"; w = f.getlength(tx); z = ic("warn").resize((120, 108), Image.LANCZOS); x0 = (W - w) / 2
    d.text((540, 150), tx, (255, 255, 255), f, "mm", stroke_width=3, stroke_fill=(110, 0, 8)); im.alpha_composite(z, (int(x0 - 148), 96)); im.alpha_composite(z, (int(x0 + w + 28), 96)); return im
@lru_cache(None)
def glint(): a = np.zeros((BH, 260, 4), np.uint8); a[..., :3] = 255; x = np.arange(260)[None, :] - np.arange(BH)[:, None] * -.3; a[..., 3] = (np.exp(-((x - 160) / 42.) ** 2) * 95).astype(np.uint8); return Image.fromarray(a)
@lru_cache(None)
def chips():
    im = Image.new("RGBA", (W, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(30); w = f.getlength("LUMIVANI NEWS"); d.rounded_rectangle([30, 6, 30 + w + 66, 54], 8, NAVY + (240,)); d.rectangle([30, 6, 44, 54], RED); d.text((60, 30), "LUMIVANI NEWS", (255, 255, 255), f, "lm")
    f = fontb(25); s = "Source: U.S. CPSC (Dec 10, 2026)"; w2 = f.getlength(s); x = 1050 - w2 - 32; d.rounded_rectangle([x, 8, 1050, 52], 8, (0, 0, 0, 165)); d.text((x + 16, 30), s, (240, 242, 246), f, "lm"); return im
@lru_cache(None)
def low():                                                             # 흐르는 자막 줄 + 그 아래는 화면을 어둡게만
    h = H - TY; a = np.zeros((h, W, 4), np.uint8); y = np.linspace(0, 1, h)[:, None]; a[..., 0], a[..., 1], a[..., 2] = 5, 11, 30; a[..., 3] = (np.clip(.30 + y * .62, 0, .9) * 255 * np.ones((1, W))).astype(np.uint8); im = Image.fromarray(a); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 78], (255, 255, 255)); d.rectangle([0, 78, W, 88], RED); return im
@lru_cache(None)
def tick(): f = font(37); w = int(f.getlength(TICK)); im = Image.new("RGBA", (w, 78), (0, 0, 0, 0)); ImageDraw.Draw(im).text((0, 39), TICK, INK, f, "lm"); return im
@lru_cache(None)
def tag(n, dram=False):
    f = font(46); w = int(f.getlength(n)); g = font(27); im = Image.new("RGBA", (W, 82), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 26, 82], RED); d.rectangle([26, 0, 26 + w + 60, 82], (255, 255, 255)); d.text((56, 41), n, INK, f, "lm"); x = 26 + w + 60; d.polygon([(x, 0), (x + 34, 0), (x + 8, 82), (x, 82)], RED)
    if dram: q = g.getlength("DRAMATIZATION"); d.rounded_rectangle([x + 50, 22, x + 50 + q + 32, 70], 8, (0, 0, 0, 190)); d.text((x + 66, 46), "DRAMATIZATION", (255, 255, 255), g, "lm")
    return im
def hud(fr, t, name=None, dram=False, t0=0.):
    fr.alpha_composite(band(), (0, 0)); x = int((t % 2.4) / 2.4 * 1900 - 400)
    if -260 < x < W: g = glint(); a, b = max(0, x), min(W, x + 260); fr.alpha_composite(g.crop((a - x, 0, b - x, BH)), (a, 0))
    fr.alpha_composite(chips(), (0, BH + 20)); fr.alpha_composite(low(), (0, TY)); k = tick(); x = -int(t * 225) % k.width - k.width
    while x < W:
        a, b = max(0, x), min(W, x + k.width)
        if b > a: fr.alpha_composite(k.crop((a - x, 0, b - x, 78)), (a, TY))
        x += k.width
    if name: q = tag(name, dram); u = ease((t - t0) / .22); fr.alpha_composite(q.crop((int(W * (1 - u)), 0, W, 82)), (0, TY - 82)) if u > .02 else None
CY = 1290
def caption(txt, size=96):
    runs = [(p, j % 2) for j, p in enumerate(txt.split("*")) if p]
    while font(size).getlength("".join(p for p, _ in runs)) > 850: size -= 2
    f = font(size); im = Image.new("RGBA", (W, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = sum(f.getlength(p) for p, _ in runs)
    for lay in (0, 1):
        x = (W - w) / 2
        for p, a in runs: d.text((x, 95), p, YEL if a else (255, 255, 255), f, "lm", stroke_width=0 if lay else 15, stroke_fill=(0, 0, 0)); x += f.getlength(p)
    return im
CAPS = [(c[1], c[2], caption(c[0].strip())) for l in LN for c in l["caps"]]
CAPS = [(a if j else 0, min(CAPS[j + 1][0], b + .12) if j + 1 < len(CAPS) else TOTAL, im) for j, (a, b, im) in enumerate(CAPS)]
def subs(fr, t, y=CY):
    for j, (a, b, im) in enumerate(CAPS):
        if a <= t < b: k = .74 + .26 * pop((t - a) / .16) if a > 0 and t - a < .16 else 1; blit(fr, ("cap", j), im, mat(540, y, 0, k, k, 540, 95))
@lru_cache(None)
def bars():                                                            # 전환 막대: 빨강·흰색·남색 빗금
    im = Image.new("RGBA", (1500, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = 420
    for x, w, c in ((0, 150, NAVY), (150, 46, (255, 255, 255)), (196, 560, RED), (756, 46, (255, 255, 255)), (802, 150, NAVY)): d.polygon([(x + s, 0), (x + w + s, 0), (x + w, H), (x, H)], c)
    return im
WD = .19
def wipe(prev, nxt, t, tb, D=WD):                                      # 부드러운 전환: 번진 사선 경계 + 가는 빨간 띠
    if not -D <= t - tb < D: return prev() if t < tb else nxt()
    u = (t - tb + D) / (2 * D); u = u * u * (3 - 2 * u); x = W + 420 - u * (W + 1100); a = prev(); b = nxt()
    y, X = np.ogrid[0:H, 0:W]; e = X - (x + 260 * (1 - y / H)); m = Image.fromarray((np.clip(e / 150 + .5, 0, 1) * 255).astype(np.uint8)); a = a.copy(); a.paste(b, (0, 0), m)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); [d.polygon([(x + 260 + p, 0), (x + 260 + q, 0), (x + q, H), (x + p, H)], c) for p, q, c in ((-16, 16, (222, 20, 32, 235)), (16, 23, (255, 255, 255, 220)))]; a.alpha_composite(o); return a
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
        wav, vid, out = os.path.join(B, "mix.wav"), os.path.join(B, "v.mp4"), os.path.join(FIN, "1224-01_final_v4.mp4"); sf.write(wav, VO + mix(), SR, subtype="FLOAT")
        if m == "make":
            ed = [round(NF * j / N) for j in range(N + 1)]; ps = [subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(H_, "run.py"), "build.py", "part", str(j), str(ed[j]), str(ed[j + 1])]) for j in range(N)]; assert not any([p.wait() for p in ps])
            open(os.path.join(B, "l.txt"), "w").write("".join(f"file 'p{j}.mp4'\n" for j in range(N))); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(B, "l.txt"), "-c", "copy", vid], check=True)
        g = 0.
        for _ in range(6):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-c:v", "copy", "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.80:level=false:attack=3:release=60,aresample=48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True); I, P = measure(out)
            if abs(I + 15) < .15: break
            g += -15 - I
        mob = os.path.join(FIN, "1224-01_mobile_v4.mp4"); br = int(6.4e6 * 8 / TOTAL / 1000) - 128
        for q in (1, 2): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-b:v", f"{br}k", "-pass", str(q), "-passlogfile", os.path.join(B, "2p"), "-pix_fmt", "yuv420p", *(["-an", "-f", "null", "NUL"] if q == 1 else ["-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", mob])], check=True)
        print(f"{out}\n길이 {TOTAL:.2f}초 / {I} LUFS / 최대 {P} dBTP / {os.path.getsize(out)/1e6:.1f}MB / 휴대폰용 {os.path.getsize(mob)/1e6:.1f}MB")

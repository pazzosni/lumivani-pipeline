# -*- coding: utf-8 -*-
"""로아 vs 메이플 v2: v1(build.py) + 직접 그린 아이콘·쇼케이스 글자.  run.py build2.py sheet 이름 t1,t2,.. | strip 이름 t0 t1 간격 | make 이름.mp4"""
import os, sys, json, math, subprocess
from functools import lru_cache
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(os.path.dirname(H_)); A_ = os.path.join(H_, "_build"); B = os.path.join(H_, "_build2")   # A_=v1에서 만든 목소리(읽기만), B=v2 임시 파일
W, H, FPS, SR = 1080, 1920, 30, 48000; WY, WH = 480, 1020
C = json.load(open(os.path.join(H_, "script.json"), encoding="utf-8")); S = C[C["lang"]]
T = json.load(open(os.path.join(H_, "timeline.json"), encoding="utf-8")); TOTAL = T["total"]; LN = T["lines"]; NF = round(TOTAL * FPS)
PK = json.load(open(os.path.join(H_, "pick.json"), encoding="utf-8")) if os.path.exists(os.path.join(H_, "pick.json")) else {}
YEL, INK, RED = (255, 222, 40), (24, 24, 32), (230, 36, 44)
ease = lambda x: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., x)))
sin, cos, pi = math.sin, math.cos, math.pi
def pop(u): u = max(0., min(1., u)); return 1 - math.exp(-6 * u) * cos(9 * u)
@lru_cache(None)
def font(s): return ImageFont.truetype(os.path.join(UP, "fonts", "Inter-ExtraBold.otf"), int(s))
def cap(l, c, e=1): return LN[l]["caps"][c][e]                       # l번째 줄 c번째 자막이 시작하는 시각
ST = [0.] + [round(l["start"] - .17, 3) for l in LN[1:]] + [TOTAL]     # 장면이 바뀌는 시각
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
# ---------------- 머리 ----------------
@lru_cache(None)
def hp(n): return Image.open(os.path.join(H_, "heads", n + ".png")).convert("RGBA")
def outline(im, r=13):
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(r * .7)).point(lambda v: max(0, min(255, (v - 14) * 10))); o = Image.new("RGBA", im.size, (255, 255, 255, 0)); o.putalpha(a); o.alpha_composite(im); return o
PAD = 60                                                             # 테두리가 잘리지 않게
def pad(im): o = Image.new("RGBA", (1000 + 2 * PAD, 1000 + 2 * PAD), (0, 0, 0, 0)); o.paste(im, (PAD, PAD)); return o
@lru_cache(None)
def hbase(n, dim=1.):
    im = outline(pad(hp(n))); return tint(im, dim)
def tint(im, dim, sat=1.):
    if isinstance(dim, (int, float)): dim = (dim,) * 3
    if dim == (1, 1, 1) and sat == 1: return im
    a = np.asarray(im).astype(np.float32).copy(); g = a[..., :3].mean(2, keepdims=True); a[..., :3] = (g + (a[..., :3] - g) * sat) * np.array(dim, np.float32); return Image.fromarray(a.clip(0, 255).astype(np.uint8), im.mode)
@lru_cache(300)
def head(who, ex, m, dim=1.):
    im = hbase(who + "_base", dim).copy()
    for p in (f"{who}_{ex}", "M_" + m, who + "_top"): im.alpha_composite(tint(hp(p), dim), (PAD, PAD))
    return im
# ---------------- 음성·입 ----------------
def up2(s): return np.fft.irfft(np.pad(np.fft.rfft(s), (0, len(s) // 2)), 2 * len(s)) * 2
def voice():
    v = np.zeros(int(TOTAL * SR))
    for l in LN:
        s, sr = sf.read(os.path.join(A_, f"l{l['i']}.wav")); assert sr == 24000; s = s[:len(s) // 2 * 2]; s = up2(s); s *= .11 / np.sqrt(np.mean(s ** 2)); i = int(l["start"] * SR); s = s[:len(v) - i]; v[i:i + len(s)] += s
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
# ---------------- 사람 ----------------
BEAT = dict(A=(.66, 0.), B=(.61, 1.3), C=(.68, .5), D=(.64, 2.1), E=(.59, 3.0), F=(.63, 4.2))   # 사람마다 다른 박자
@lru_cache(None)
def body(n, dim, sat): return tint(Image.open(os.path.join(H_, "그림", n + ".png")).convert("RGBA"), dim, sat)
BIG = 1.42                                                           # 진짜 머리보다 몇 배 크게
def person(fr, cam, t, who, bod, x, y, hh, ex="calm", mode="listen", dim=1., sat=1., hdim=None, rot=0., amp=1., mouth=None, flip=False, tw=1.):
    """(x,y)=턱 자리, hh=화면 속 그림머리 높이. mode: talk / listen / back / cheer"""
    p = PK[bod]; img = body(bod, dim, sat); per, ph = BEAT[who]; k = hh / (BIG * p["hh"]); cx, cy = p["chin"]; bk = mode == "back"
    if mode == "listen": per *= 1.55
    w = 2 * pi * t / per * tw + ph; A, q = dict(talk=(5, .12), cheer=(6, .13), listen=(2.5, .06), back=(7, .18))[mode]; A *= amp; q *= amp
    ang = A * sin(w); sy = 1 - q * (.5 - .5 * cos(w * 1 + .7)); sx = 1 + (1 - sy) * .45
    fx = -1 if flip else 1; bot = (img.height - cy) * k
    MB = cam @ mat(x, y + bot, rot + 1.0 * (1.5 if mode == "cheer" else 1) * sin(w - .5), fx * k, k, cx, img.height)       # 몸은 아래를 축으로 ±1도
    n = MB @ np.array([cx, cy, 1.]); hs = hh / 782 * math.sqrt(abs(np.linalg.det(cam[:2, :2]))); hd = dim if hdim is None else hdim
    if isinstance(hd, tuple): hd = tuple(hd)
    if bk: hi, hk = hbase(who + "_back", hd), (who, "bk", hd); py = p.get("hpy", 860)
    else:
        pn = "n" if ex in ("sad", "wow", "firm") else "p"
        if (t + ph * .7) % (2.1 + ph * .2) < .1 and ex != "wow": ex = "blink"
        i = min(NF - 1, int(t * FPS + .01))
        if mouth is None: mouth = MO[i] if mode == "talk" else [2, 3, 3, 2][int(t * 7.5 + ph) % 4] if mode == "cheer" else 0
        if ex == "wow" and not mouth: mouth = 1
        if ex == "blink": pn = "p" if mode == "cheer" else pn
        hi, hk = head(who, ex, pn + str(mouth), hd), (who, ex, pn, mouth, hd); py = 856
    MH = mat(n[0], n[1], rot + ang, hs * sx, hs * sy, 500 + PAD, py + PAD)
    if bk: blit(fr, hk, hi, MH); blit(fr, (bod, dim, sat), img, MB)
    else:
        blit(fr, (bod, dim, sat), img, MB); blit(fr, hk, hi, MH)
        if "front" in p: blit(fr, (bod + "_front", dim, sat), body(bod + "_front", dim, sat), MB)
# ---------------- 글자·소품 ----------------
def wtext(t, s, c, st=0, sc=(0, 0, 0)):
    f = font(s); w = int(f.getlength(t)); im = Image.new("RGBA", (w + 4 * st + 40, int(s * 1.35) + 2 * st), (0, 0, 0, 0)); ImageDraw.Draw(im).text((im.width / 2, im.height / 2), t, c, f, "mm", stroke_width=st, stroke_fill=sc); return im
@lru_cache(None)
def word(t, s=120, c=(255, 255, 255), st=14, sc=(0, 0, 0)): return wtext(t, s, c, st, sc)
@lru_cache(None)
def bubble(t, s=74, tail=-1):
    f = font(s * 2); w = int(f.getlength(t)) + 130; h = s * 2 + 110; im = Image.new("RGBA", (w + 20, h + 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im); tx = w * (.3 if tail < 0 else .7)
    for g, c in ((9, (0, 0, 0)), (0, (255, 255, 255))):
        d.rounded_rectangle([10 + 9 - g, 10 + 9 - g, w - 9 + g, h - 9 + g], 80, c); d.polygon([(tx - 42 - g, h - 14), (tx + 42 + g, h - 14), (tx + tail * 46 - g * .5 * tail, h + 82 + g)], c)
    d.text((w / 2 + 5, h / 2 + 4), t, INK, f, "mm"); return im
@lru_cache(None)
def stamp(t, s=92):
    f = font(s); w = int(f.getlength(t)) + 80; im = Image.new("RGBA", (w, int(s * 1.7)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([4, 4, w - 4, im.height - 4], 20, (255, 255, 255), RED, 12); d.text((w / 2, im.height / 2), t, RED, f, "mm"); return im
@lru_cache(None)
def heart(c):
    im = Image.new("RGBA", (720, 690), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = np.linspace(0, 2 * pi, 90); P = [(360 + 18.3 * 16 * sin(a) ** 3, 300 - 18.3 * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a))) for a in u]
    d.polygon(P, c); d.line(P + P[:2], (255, 255, 255), 33, "curve"); d.ellipse([174, 144, 276, 228], (255, 225, 230)); return im.resize((240, 230), Image.LANCZOS)
@lru_cache(None)
def bolt():
    P = [(150, 0), (20, 430), (140, 420), (50, 1040), (250, 330), (130, 345), (250, 0)]; im = Image.new("RGBA", (300, 1060), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon(P, YEL); d.line(P + P[:2], (255, 255, 255), 14, "curve"); return im
def put(fr, cam, k, im, x, y, s=1., ang=0., a=1.): blit(fr, k, im, cam @ mat(x, y, ang, s, s, im.width / 2, im.height / 2), a)
def wob(t, p=.7, a=4., ph=0.): return a * sin(2 * pi * t / p + ph)
def popw(fr, cam, t, t0, txt, x, y, s=1., size=120, c=(255, 255, 255), a=4., p=.7, slam=False):       # 떠다니는 글자: 톡 나타나서 기우뚱
    if t < t0: return
    u = t - t0; im = word(txt, size, c); k = (2.4 - 1.4 * ease(u / .12) if u < .12 else 1 + .08 * math.exp(-(u - .12) * 9) * sin((u - .12) * 40)) if slam else pop(u / .28)
    put(fr, cam, (txt, size, c), im, x, y + 7 * sin(2 * pi * t / p * .5), s * k * (1 + .03 * sin(2 * pi * t / p + 1)), wob(t, p, a), min(1, u / .05))
# ---------------- v2: 아이콘·쇼케이스 글자 ----------------
ARK, MAP = (120, 215, 255), (255, 165, 50)
@lru_cache(None)
def icon(n, side=False):                                             # 그림 + 게임 이름 (side=옆으로 나란히)
    im = Image.open(os.path.join(H_, "icons", n + ".png")).convert("RGBA"); q = Image.new("RGBA", (1120, 1120), (0, 0, 0, 0)); q.paste(im, (60, 60)); im = outline(q, 24); im = im.crop(im.getbbox()); im = im.resize((round(im.width * 520 / im.height), 520), Image.LANCZOS)
    w = word(*{"ark": ("LOST ARK", 150, ARK), "maple": ("MAPLESTORY", 150, MAP)}[n], 20); w = w.crop(w.getbbox())
    if side: im = im.resize((round(im.width * .56), round(520 * .56)), Image.LANCZOS); W2, H2 = im.width + w.width + 8, max(im.height, w.height); a, b = (0, (H2 - im.height) // 2), (im.width + 8, (H2 - w.height) // 2)
    else: W2, H2 = max(im.width, w.width), im.height + w.height - 14; a, b = ((W2 - im.width) // 2, 0), ((W2 - w.width) // 2, im.height - 14)
    m = 70; o = Image.new("RGBA", (W2 + 2 * m, H2 + 2 * m), (0, 0, 0, 0)); g = Image.new("L", o.size, 0); g.paste(im.getchannel("A"), (a[0] + m, a[1] + m)); g = g.filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * .7))
    o.paste(Image.new("RGBA", o.size, (ARK if n == "ark" else (255, 205, 120)) + (0,))); o.putalpha(g); o.alpha_composite(im, (a[0] + m, a[1] + m)); o.alpha_composite(w, (b[0] + m, b[1] + m)); return o
def icn(fr, c, t, t0, t1, n, x, y, w, side=False):                   # t0에 0.15초 만에 뿅, 기우뚱거리다 t1에 쏙. w=화면 속 너비
    if not t0 <= t < t1: return
    im = icon(n, side); u = (t - t0) / .15; k = 1.18 * ease(u) if u < 1 else 1 + .18 * math.exp(-(u - 1) * 2.2) * cos((u - 1) * 2.6); k *= ease((t1 - t) / .1)
    put(fr, c, ("icon", n, side), im, x, y + 5 * sin(2 * pi * (t - t0) / 1.1), w / (im.width - 140) * k, wob(t - t0, .62, 2.5 if side else 6))
@lru_cache(None)
def metal(t, s, cols, edge, rim, track=0):                           # 우리 식 쇼케이스 글자: 위아래로 빛이 바뀌는 면 + 테두리 두 겹
    f = font(s); w = int(sum(f.getlength(ch) + track for ch in t) - track); im = Image.new("RGBA", (w + 120, int(s * 1.25) + 90), (0, 0, 0, 0)); hh = im.height
    def lay(st):
        m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m); x = 60
        for ch in t: d.text((x, hh / 2), ch, 255, f, "lm", stroke_width=st); x += f.getlength(ch) + track
        return m
    g = np.zeros((hh, im.width, 3)); y = (np.arange(hh) - (hh / 2 - s * .38)) / (s * .76); P_ = [0, .48, .52, 1]
    for c in range(3): g[..., c] = np.interp(y, P_, [q[c] for q in cols])[:, None]
    gl = lay(20).filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .75)); im.paste(rim + (255,), (0, 0), gl); im.paste(edge + (255,), (0, 0), lay(17)); im.paste(rim + (255,), (0, 0), lay(7)); im.paste(edge + (255,), (0, 0), lay(3)); im.paste(Image.fromarray(g.astype(np.uint8)), (0, 0), lay(0)); return im
GOLD = ((255, 252, 225), (255, 214, 90), (250, 160, 30), (255, 205, 90)); SILV = ((255, 255, 255), (200, 224, 250), (110, 160, 225), (205, 232, 255))
def slam(fr, c, t, t0, key, im, x, y, w, ph=0.):                      # 쾅
    if t < t0: return
    u = t - t0; k = 2.3 - 1.3 * ease(u / .12) if u < .12 else 1 + .05 * math.exp(-(u - .12) * 9) * sin((u - .12) * 40); put(fr, c, key, im, x, y, w / (im.width - 120) * k, wob(t, 1.1, 1.3, ph), min(1, u / .05))
def flash(fr, t, t0, col, d=.3):
    if 0 <= t - t0 < d: fr.alpha_composite(Image.new("RGBA", (W, WH), col + (int(150 * (1 - (t - t0) / d) ** 2),)))
def dark(fr, a):
    if a > .01: fr.alpha_composite(Image.new("RGBA", (W, WH), (0, 0, 8, int(255 * a))))
@lru_cache(None)
def bgim(n, dim, sat): return tint(Image.open(os.path.join(H_, "그림", n + ".png")).convert("RGB"), dim, sat).convert("RGBA")
def bg(fr, cam, n, dim=1., sat=1., s=1.0, x=540, y=510): im = bgim(n, dim, sat); blit(fr, (n, dim, sat), im, cam @ mat(x, y, 0, s, s, im.width / 2, im.height / 2))
def cam(z, x=540, y=510, sx=0, sy=0):                                # 장면 속 (x,y)를 보며 z배
    return np.array([[z, 0, 540 - x * z + (x - 540) * 0 + sx], [0, z, 510 - y * z + sy], [0, 0, 1.]])
FIX = cam(1, 540, 510)
def look(z, x, y, sh=0, t=0):                                        # 화면 밖이 보이지 않게 가운데로 붙잡음 (배경은 1152x1088)
    hw, hh = 540 / z, 510 / z; x = min(max(x, hw - 30), 1080 - hw + 30); y = min(max(y, hh - 28), 1020 - hh + 28); return cam(z, x, y, sh * sin(t * 90), sh * cos(t * 77))
def punch(t, t0, d=.16): u = (t - t0) / d; return 0. if u <= 0 else ease(u) if u < 1 else 1 + .06 * math.exp(-(u - 1) * 1.6) * sin((u - 1) * 2.4)
def shake(t, t0, a=14, d=.3): return a * (1 - (t - t0) / d) if 0 <= t - t0 < d else 0
def beams(fr, col, t, k=1.):                                         # 무대 조명 빛줄기
    o = Image.new("RGBA", (270, 255), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for i in range(5):
        x = 27 + i * 54; a = .45 * sin(t * 2.6 + i * 1.7); d.polygon([(x - 3, -5), (x + 3, -5), (x + 270 * a + 26, 260), (x + 270 * a - 26, 260)], col + (int(46 * k),))
    fr.alpha_composite(o.filter(ImageFilter.GaussianBlur(3)).resize((1080, WH), Image.BILINEAR))
# ---------------- 장면 ----------------
I1, I5, I7, S6, S8 = 1.04, 12.78, 21.62, cap(5, 1) - .04, cap(7, 1) - .37; TC = cap(5, 2) + .24   # 목소리에서 게임 이름·행사 이름이 시작되는 시각(파형으로 잼)
def s1(fr, t):
    t2 = cap(0, 2) - .06
    if t < t2:
        c = look(1.02 + .05 * t / t2, 560, 480); bg(fr, c, "bg1"); r = pop((t + .13) / .34); h = 1 - r
        person(fr, c, t, "B", "B_peek", 690, 470 + 420 * h, 360, "joy" if t > cap(0, 1) else "calm", "talk", rot=-4 + 8 * h)
        im = bgim("part", 1., 1.); p = PK["part"]; blit(fr, "part", im_part(), c @ mat(540, 610, 0, 1.02, 1.02, im.width / 2, p["top"]))
        person(fr, c, t, "A", "A_back", 270, 745, 430, mode="back")
    else:
        z = 1.05 + .55 * punch(t, t2 + .02, .18); c = look(z, 540, 440 - 60 * (z - 1), shake(t, t2 + .1), t); bg(fr, c, "bg1"); person(fr, c, t, "A", "A_type", 540, 500, 370, "wow", "talk", amp=1.1)
        for i in range(3): popw(fr, FIX, t, t2 + .12 + i * .06, "!", 890 + i * 58, 190 - i * 25, 1, 150, YEL, 10, .5)
    icn(fr, FIX, t, I1, 2.2, "ark", 144, 165, 218)
@lru_cache(None)
def im_part(): return Image.open(os.path.join(H_, "그림", "part.png")).convert("RGBA")
GR = (.62, .66, .74)
def s2(fr, t):
    u = (t - ST[1]) / (ST[2] - ST[1]); tp = cap(1, 2) - .03; c = look(1.03 + .07 * u + .2 * punch(t, tp), 540, 400, shake(t, tp, 8), t); bg(fr, c, "bg2", (.85, .88, .95), .5)
    person(fr, c, t, "A", "A_type", 540, 425, 290, "sad", "talk", GR, .35, (.86, .88, .93)); popw(fr, FIX, t, cap(1, 0) + .35, "2 YEARS...", 290, 95, 1, 92, (215, 222, 235), 5, .8); popw(fr, FIX, t, tp, "SLUMP", 840, 115, 1, 118, (120, 170, 255), 7, .7, True)
def s3(fr, t):
    u = (t - ST[2]) / (ST[3] - ST[2]); c = look(1.03 + .08 * u, 540, 520); bg(fr, c, "bg3", .95, .6); g = 1.08 - .26 * u; st = lambda ph: abs(sin(2 * pi * t / .62 + ph))
    for w, b, x, d, ph in (("B", "B_back", 540, .80, 1.1), ("F", "F_back", 235, 1., 0), ("E", "E_back", 850, .97, 2.0)):
        k = g * d; hh = 270 * k; person(fr, c, t, w, b, 540 + (x - 540) * (1 - .22 * u), 455 - 30 * u - 22 * k * st(ph), hh, mode="back", dim=(.72, .76, .84), sat=.7, hdim=(.88, .9, .95), rot=2.6 * sin(2 * pi * t / 1.24 + ph))
    t0 = cap(2, 1) - .3
    if t > t0: put(fr, FIX, "out", bubble("I'm out.", 74, -1), 650 - 50 * u, 100 + 6 * sin(t * 6), .62 * pop((t - t0) / .28), wob(t, .75, 5))
def s4(fr, t):
    u = (t - ST[3]) / (ST[4] - ST[3]); tp = cap(3, 3) - .04; c = look(1.03 + .05 * u, 540, 520, shake(t, tp, 16), t); bg(fr, c, "bg4"); g = .74 + .24 * ease(u * 1.15); hop = lambda ph: abs(sin(2 * pi * t / .56 + ph))
    for w, b, x, y, d, ph in (("B", "B_walk", 450, 520, .86, .9), ("F", "F_walk", 185, 580, 1., 0), ("E", "E_walk", 696, 590, .8, 1.9)):
        person(fr, c, t, w, b, 540 + (x - 540) * (.72 + .22 * u), y + 30 * u - 46 * g * hop(ph), 262 * g * d, "joy", "talk" if t < tp else "cheer", (1.04, 1., .95), flip=w == "E", rot=2.4 * sin(2 * pi * t / 1.12 + ph))
    icn(fr, FIX, t, tp, 99, "maple", 540, 150, 970, True)
AUD = [("F", "F_back", 120, 800, 250), ("A", "A_back2", 395, 850, 270), ("E", "E_back", 690, 815, 255), ("B", "B_back", 965, 845, 265)]
def crowd(fr, c, t, dim, dy=0, hop=1.):
    for i, (w, b, x, y, hh) in enumerate(AUD): person(fr, c, t, w, b, x, y + dy - 34 * hop * abs(sin(2 * pi * t / .58 + i * 1.3)), hh, mode="back", dim=dim, hdim=dim)
RH = np.random.default_rng(5); HEARTS = [(40 + 1000 * ((i * .618) % 1), RH.uniform(0, 1.6), RH.uniform(260, 420), RH.uniform(.32, .72), RH.uniform(0, 6)) for i in range(26)]
def hearts(fr, c, t, t0):
    for x, d, v, s, ph in HEARTS:
        u = t - t0 - d * 1.15
        if 0 < u < 2.6: put(fr, c, ("h", ph > 3), heart((255, 70, 110) if ph > 3 else (255, 120, 60)), x + 34 * sin(u * 5 + ph), 900 - v * u * 1.1, s * pop(u / .25), 16 * sin(u * 7 + ph), min(1, (2.6 - u) * 3))
def s5(fr, t):
    u = (t - ST[4]) / (ST[5] - ST[4]); ta, tb = cap(4, 2) - .05, cap(4, 4) - .02; k = punch(t, ta) - punch(t, tb, .2); c = look(1.03 + .05 * u + .42 * k, 540, 330 + 160 * (1 - k), shake(t, tb + .1, 16), t); bg(fr, c, "bg5"); beams(fr, (255, 210, 120), t)
    hearts(fr, c, t, cap(4, 3) - .1)
    person(fr, c, t, "C", "C_mic", 540, 480, 350, "calm" if t < cap(4, 1) else "joy" if t > cap(4, 3) else "firm" if t > tb else "calm", "talk", (1.05, .98, .9)); crowd(fr, c, t, (.62, .5, .42))
    popw(fr, FIX, t, cap(4, 0), "WHY?", 225, 150, 1, 130, YEL, 7, .6) if t < ta else None
    if t > tb: popw(fr, FIX, t, tb, "HUGE!", 885, 110, 1, 112, YEL, 7, .6, True)
    icn(fr, FIX, t, I5, 14.2, "maple", 182, 180, 280)
def s6(fr, t):
    tc = TC; ts = S6
    if t < tc:
        p = PK["bg5"]["screen"]; c = look(1.12 + .1 * (t - ST[5]) + .14 * punch(t, ts), p[0], p[1] + 60, shake(t, ts + .05, 12), t); bg(fr, c, "bg5"); beams(fr, (255, 210, 120), t, .7)
        on = ease((t - ts) / .1); dark(fr, .62 - .22 * on); beams(fr, (255, 190, 80), t, 2.6 * on); flash(fr, t, ts, (255, 225, 150))
        crowd(fr, c, t, (.62, .5, .42), 95, .7)
        popw(fr, FIX, t, 17.95, "MapleStory Winter Showcase", 540, 455, 1, 62, (255, 226, 150), 1.2, 1.1); slam(fr, FIX, t, ts, "sel", metal("SELECTION", 190, GOLD, (110, 40, 0), (255, 240, 200), 6), 540, 290, 950)
    else:
        tk = cap(5, 3) - .02; c = look(1.03 + .3 * punch(t, tc + .05, .2) + .03 * (t - tc), 540, 420, shake(t, tk + .1, 20), t); bg(fr, c, "bg9"); person(fr, c, t, "E", "E_phone", 540, 465, 360, "wow", "talk", amp=1.1)
        if t > tk: u = t - tk; k = 2.3 - 1.3 * ease(u / .12); im = stamp2(); put(fr, FIX, "st", im, 850, 690, .72 * k, -8 + wob(t, .8, 1.8), min(1, u / .05))
@lru_cache(None)
def stamp2():                                                        # 두 줄 도장: 휴대폰 옆에 찍히게 작게
    im = Image.new("RGBA", (570, 270), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([5, 5, 565, 265], 26, (255, 255, 255), RED, 14); d.text((285, 86), "SOLD OUT", RED, font(fitsize("SOLD OUT", 480)), "mm"); d.text((285, 194), "IN 1 MIN", RED, font(84), "mm"); return im
def s7(fr, t):
    u = (t - ST[6]) / (ST[7] - ST[6]); tp = cap(6, 1) + .12; c = look(1.03 + .08 * u + .36 * punch(t, tp), 540, 420, shake(t, tp + .08, 14), t); bg(fr, c, "bg7"); beams(fr, (120, 180, 255), t)
    person(fr, c, t, "D", "D_mic", 540, 495, 370, "firm", "talk", (.9, .96, 1.08), hdim=(.97, .99, 1.)); popw(fr, FIX, t, tp + .1, "NEW DIRECTOR", 540, 775, 1, 122, (120, 215, 255), 3, .7, True)
    icn(fr, FIX, t, I7, 22.24, "ark", 902, 180, 276)
def s8(fr, t):
    if t < cap(7, 2) - .05:                                          # 로스트아크 쇼케이스 글자 (메이플의 SELECTION 과 섞지 않음)
        c = look(1.05 + .05 * (t - ST[7]) + .1 * punch(t, S8), 540, 480, shake(t, S8 + .05, 13), t); bg(fr, c, "bg7"); on = ease((t - S8) / .1); dark(fr, .6 - .35 * on); beams(fr, (90, 160, 255), t, .6 + 2.2 * on); flash(fr, t, S8, (170, 210, 255)); crowd(fr, c, t, (.42, .5, .75), 95, .7)
        popw(fr, FIX, t, ST[7] + .3, "Lost Ark 2026 Winter Showcase", 540, 520, 1, 62, (195, 225, 255), 1.2, 1.1); slam(fr, FIX, t, S8, "wg1", metal("WAR OF", 170, SILV, (12, 26, 84), (190, 220, 255), 6), 540, 145, 600); slam(fr, FIX, t, S8 + .05, "wg2", metal("THE GODS", 190, SILV, (12, 26, 84), (190, 220, 255), 6), 540, 340, 900, .4); return
    u = (t - ST[7]) / (ST[8] - ST[7]); tp = cap(7, 2) - .05; c = look(1.0 + .03 * u + .03 * punch(t, tp), 540, 520, shake(t, cap(7, 3), 8, .6), t); bg(fr, c, "bg8", s=1.03); beams(fr, (110, 180, 255), t, 1.2); j = lambda ph: (26 + 26 * punch(t, tp)) * abs(sin(2 * pi * t / .52 + ph))
    for w, b, x, y, hh, ph in (("A", "A_cheer", 580, 490, 225, 1.), ("F", "F_cheer", 385, 680, 235, 0), ("E", "E_cheer", 772, 752, 245, 2.)): person(fr, c, t, w, b, x, y - j(ph), hh, "joy", "cheer", (.82, .9, 1.1), hdim=(.95, .98, 1.), flip=w == "E")
    t0 = cap(7, 3) - .1
    if t > t0: put(fr, FIX, "woo", bubble("WOOO!", 80, -1), 835, 120, .58 * pop((t - t0) / .28), wob(t, .5, 7))
def s9(fr, t):
    u = (t - ST[8]) / (ST[9] - ST[8]); tp = cap(8, 2) - .04; c = look(1.03 + .06 * u + .08 * punch(t, tp), 560, 480); bg(fr, c, "bg9"); person(fr, c, t, "B", "B_thumb", 800, 400, 300, "joy", "listen", amp=1.6); person(fr, c, t, "A", "A_type", 370, 450, 295, "calm" if t < cap(8, 1) else "joy", "talk"); hearts2(fr, c, t, tp)
def hearts2(fr, c, t, t0):
    for i in range(6):
        u = t - t0 - i * .11
        if 0 < u < 1.3: put(fr, c, ("h", True), heart((255, 70, 110)), (70, 620, 130, 560, 60, 610)[i] + 26 * sin(u * 6 + i), 330 - 230 * u + 60 * (i % 2), .42 * pop(u / .2), 15 * sin(u * 8 + i), min(1, (1.3 - u) * 3))
def s10(fr, t):
    t1, t2, t3 = ST[9], cap(9, 1) - .06, cap(9, 2) - .04; u = (t - t1) / (ST[10] - t1)
    def half(n, w, b, col, dim, on, talk, x0, left, name, nc):
        f = Image.new("RGBA", (W, WH), (0, 0, 0, 255)); k = punch(t, on, .15); c = look(1.03 + .06 * u + .12 * shake(t, on + .1, 1, .3) + .06 * k, 540, 500); bg(f, c, n, .8); beams(f, col, t)
        x = 262 if left else 812; person(f, c, t, w, b, x + (1 - ease((t - t1) / .25)) * (-300 if left else 300), 560, 345, "firm", "talk" if talk else "listen", dim, hdim=(.96, .98, 1.) if left else (1., .97, .93)); icn(f, FIX, t, on, 99, name, 236 if left else 806, 720, 300 if left else 330); return f
    fr.alpha_composite(half("bg7", "D", "D_arms", (120, 180, 255), (.9, .96, 1.08), t1 + .2, t < t2 or t >= t3, 0, True, "ark", None)); r = half("bg5", "C", "C_arms", (255, 210, 120), (1.05, .98, .9), t2, t >= t2, 0, False, "maple", None)
    m = Image.new("L", (W, WH), 0); sl = 60; ImageDraw.Draw(m).polygon([(540 + sl, 0), (W, 0), (W, WH), (540 - sl, WH)], 255); fr.paste(r, (0, 0), m); im = bolt(); c1 = look(1, 540, 510, shake(t, t3, 18, .4), t); put(fr, c1, "bolt", im, 540, 505, 1. + .03 * sin(t * 40), wob(t, .4, 1.2), 1.)
    v = t - t3 + .9; k = pop(v / .3) * (1 + .22 * math.exp(-max(0, t - t3) * 7) * (t > t3)); put(fr, c1, "vs", word("VS", 180, (255, 255, 255), 18, RED), 540, 125, k, wob(t, .5, 7)) if v > 0 else None
def s11(fr, t):
    tp = cap(10, 2) - .05; u = (t - ST[10]) / (TOTAL - ST[10]); c = look(1.03 + .06 * u + .09 * punch(t, tp), 540, 480, shake(t, tp + .1, 10), t); bg(fr, c, "bg1"); e = "hmm" if t < tp else "joy"
    person(fr, c, t, "A", "A_pop", 285, 520, 355, e, "talk"); person(fr, c, t, "B", "B_pop", 795, 515, 355, e, "listen" if t < tp else "cheer", mouth=None if t < TOTAL - .75 else 2)
    if t < tp: popw(fr, FIX, t, ST[10] + .35, "?", 545, 150, 1, 190, YEL, 12, .6)
SC = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]
def scene(i, t): fr = Image.new("RGBA", (W, WH), (0, 0, 0, 255)); SC[i](fr, t); return fr
def window(t):
    i = max(j for j in range(11) if ST[j] <= t + 1e-6); D = .1
    for b in (i, i + 1):                                              # 장면이 바뀌는 앞뒤 0.1초
        if 0 < b < 11 and abs(t - ST[b]) < D:
            e = ease((t - ST[b] + D) / (2 * D)); a, n = scene(b - 1, t), scene(b, t)
            if b in (1, 4, 8, 10): return Image.blend(a, n, e)
            o = Image.new("RGBA", (W, WH)); s = 1 if b % 2 else -1; x = round(W * e); o.paste(a, (-s * x, 0)); o.paste(n, (s * (W - x), 0)); return o
    return scene(i, t)
# ---------------- 제목·자막 ----------------
def fitsize(t, w, s=140):
    while font(s).getlength(t) > w: s -= 1
    return s
def head_title():
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    for t, y, c in zip(S["title"], (268, 392), ((255, 255, 255), YEL)): d.text((540, y), t, c, font(fitsize(t, 1000)), "mm")
    return im
BASE = head_title()
def caption(txt, size=84):
    runs = [(p, j % 2) for j, p in enumerate(txt.split("*")) if p]
    while font(size).getlength("".join(p for p, _ in runs)) > 980: size -= 2
    f = font(size); im = Image.new("RGBA", (W, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = sum(f.getlength(p) for p, _ in runs)
    for lay in (0, 1):
        x = (W - w) / 2
        for p, a in runs: d.text((x, 85), p, YEL if a else (255, 255, 255), f, "lm", stroke_width=0 if lay else 13, stroke_fill=(0, 0, 0)); x += f.getlength(p)
    return im
CAPS = [(c[1], c[2], caption(c[0].strip())) for l in LN for c in l["caps"]]
CAPS = [(a if j else 0, min(CAPS[j + 1][0], b + .12) if j + 1 < len(CAPS) else TOTAL, im) for j, (a, b, im) in enumerate(CAPS)]
def frame(i):
    t = i / FPS; fr = window(t).convert("RGBA")
    for j, (a, b, im) in enumerate(CAPS):
        if a <= t < b: k = .7 + .3 * pop((t - a) / .18) if a > 0 and t - a < .18 else 1; blit(fr, ("cap", j), im, mat(540, 910, 0, k, k, 540, 85))
    o = BASE.copy(); o.paste(fr.convert("RGB"), (0, WY)); return o
# ---------------- 소리 ----------------
def mix():
    r = np.random.default_rng(3); n = len(VO); o = np.zeros(n); X = lambda d: np.arange(int(d * SR)) / SR
    def add(q, s, a): i = max(0, int(q * SR)); s = s[:n - i]; o[i:i + len(s)] += s * a * .68
    def bp(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F, len(x))
    nm = lambda x: x / (np.abs(x).max() + 1e-9); nz = lambda d: r.standard_normal(int(d * SR)); ton = lambda f, d, k: np.sin(2 * pi * f * X(d)) * np.exp(-X(d) * k) * np.minimum(1, X(d) / .003)
    def sl(a, b, d, k): x = X(d); return np.sin(2 * pi * np.cumsum(b + (a - b) * np.exp(-x * 18)) / SR) * np.exp(-x * k) * np.minimum(1, x / .002)
    swish = lambda d=.26: nm(bp(nz(d), 500, 7000) * np.sin(pi * X(d) / d) ** 2); popn = sl(280, 900, .13, 26)
    def boom(): return nm(np.tanh(2.5 * sl(190, 45, .8, 5)) + .7 * bp(nz(.8), 60, 3000) * np.exp(-X(.8) * 13))
    def cheer(d, hi=1.):                                              # 여러 사람의 "우와" 를 흉내 낸 합성 환호
        x = X(d); s = np.zeros(len(x))
        for _ in range(26):
            f = r.uniform(190, 480) * hi; g = f * (1 + .35 * np.exp(-((x - r.uniform(.2, d * .6)) / .5) ** 2) + .012 * np.sin(2 * pi * r.uniform(4, 7) * x + r.uniform(0, 6))); p = 2 * pi * np.cumsum(g) / SR + r.uniform(0, 6); s += sum(np.sin(k * p) / k ** .8 for k in (1, 2, 3, 4)) * r.uniform(.4, 1) * np.clip((x - r.uniform(0, .25)) * 5, 0, 1)
        s = nm(s) * .55 + nm(bp(nz(d), 700, 4500)) * .5; return nm(s) * np.minimum(1, x / .15) * np.minimum(1, (d - x) / .5)
    for b in range(1, 11): add(ST[b] - .13, swish(), .13)
    add(.0, popn, .2); add(cap(0, 2) - .04, boom(), .28); add(cap(0, 2), ton(1320, .5, 8) + .6 * ton(1980, .5, 9), .06)
    add(cap(1, 0) + .35, popn, .12); add(cap(1, 2) - .03, nm(sl(330, 90, .8, 3.2)), .2); add(cap(1, 2), boom(), .2)
    for q in range(7): add(ST[2] + .15 + q * .31, nm(bp(nz(.07), 80, 900) * np.exp(-X(.07) * 60)), .10)
    add(cap(2, 1) - .3, popn, .15)
    for q in range(5): add(ST[3] + .1 + q * .28, sl(330, 620, .1, 24), .08)
    add(cap(3, 3) - .04, boom(), .28); [add(cap(3, 3) + j * .07, ton(f, .5, 7), .055) for j, f in enumerate((1047, 1319, 1568, 2093))]
    add(ST[4], cheer(1.6), .06); add(cap(4, 0), popn, .14); add(cap(4, 2) - .05, swish(.2), .12); [add(cap(4, 3) + j * .1, popn, .08) for j in range(6)]; add(cap(4, 4) - .02, boom(), .28); add(cap(4, 4), cheer(2.0), .10)
    add(cap(5, 1) - .04, boom(), .22); add(cap(5, 1), ton(988, .5, 7) + ton(1319, .5, 7), .05); add(TC, popn, .14); add(cap(5, 3) + .06, boom(), .34); add(cap(5, 3) + .06, nm(bp(nz(.09), 900, 6000) * np.exp(-X(.09) * 50)), .16)
    add(cap(6, 1) + .12, boom(), .36); add(cap(6, 1) - .22, nm(bp(nz(.35), 700, 8000)) * (X(.35) / .35) ** 2.5, .14)
    add(ST[7], cheer(LN[7]["dur"] + .3), .08); add(cap(7, 2), cheer(1.6, 1.15), .11); add(cap(7, 3) - .1, popn, .15)
    add(cap(8, 0), popn, .1); [add(cap(8, 2) + j * .08, ton(f, .5, 8), .05) for j, f in enumerate((784, 988, 1175, 1568))]
    add(ST[9] + .2, boom(), .3); add(cap(9, 1) - .06, boom(), .3); add(cap(9, 2), nm(bp(nz(.35), 1500, 9000) * (r.random(int(.35 * SR)) > .985) + .3 * bp(nz(.35), 200, 5000) * np.exp(-X(.35) * 12)), .16); add(cap(9, 2), boom(), .3)
    add(ST[10] + .35, popn, .14); add(cap(10, 2) - .05, swish(.2), .12); [add(cap(10, 2) + .1 + j * .09, ton(f, .6, 6), .05) for j, f in enumerate((784, 1047, 1319))]
    for q in (I1, cap(3, 3) - .04, I5, I7, ST[9] + .2, cap(9, 1) - .06): add(q, popn, .15); add(q + .03, ton(1568, .22, 16), .04)   # v2: 아이콘 뿅
    for q in (17.95, ST[7] + .3): add(q, popn, .07)
    add(S8, boom(), .3); [add(S8 + j * .05, ton(f, .7, 5), .04) for j, f in enumerate((587, 880, 1175))]
    bgm = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(C.get("bgm_at", 0)), "-i", os.path.join(UP, C.get("bgm", "mixkit-driving-ambition-32_bgm.mp3")), "-t", str(TOTAL), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    bgm = np.frombuffer(bgm, np.float32).astype(float); bgm *= .11 / np.sqrt(np.mean(bgm ** 2)) * 10 ** (-15 / 20); k = int(.5 * SR); bgm[-k:] *= np.linspace(1, 0, k); add(0, bgm, 1 / .68); return VO + o
def measure(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
    return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])
def grid(ts, cols, wd, path, crop=False):
    hh = round(wd * (WH / W if crop else H / W)); sh = Image.new("RGB", (cols * wd, -(-len(ts) // cols) * hh))
    for j, t in enumerate(ts):
        f = frame(min(NF - 1, round(t * FPS))); f = f.crop((0, WY, W, WY + WH)) if crop else f; f = f.resize((wd, hh), Image.LANCZOS); ImageDraw.Draw(f).text((8, 6), f"{t:.2f}", (255, 255, 255), font(26), stroke_width=4, stroke_fill=(0, 0, 0)); sh.paste(f, (j % cols * wd, j // cols * hh))
    sh.save(path, quality=88)
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2]
    if m == "sheet": grid([float(x) for x in sys.argv[3].split(",")], int(sys.argv[4]) if len(sys.argv) > 4 else 4, 520, os.path.join(H_, "preview", a), True)
    elif m == "strip": t0, t1, dt = map(float, sys.argv[3:6]); grid(list(np.arange(t0, t1, dt)), 5, 420, os.path.join(H_, "preview", a), True)
    elif m == "part":
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-threads", "2", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", os.path.join(B, f"p{a}.mp4")], stdin=subprocess.PIPE)
        for i in range(int(sys.argv[3]), int(sys.argv[4])): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    elif m == "make":
        wav, vid, out = os.path.join(B, "mix.wav"), os.path.join(B, "v.mp4"), os.path.join(H_, "final", a); sf.write(wav, mix(), SR, subtype="FLOAT"); N = 10; ed = [round(NF * j / N) for j in range(N + 1)]
        ps = [subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(H_, "run.py"), "build2.py", "part", str(j), str(ed[j]), str(ed[j + 1])]) for j in range(N)]
        assert not any([p.wait() for p in ps]); open(os.path.join(B, "l.txt"), "w").write("".join(f"file 'p{j}.mp4'\n" for j in range(N))); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(B, "l.txt"), "-c", "copy", vid], check=True); g = 0.
        for _ in range(6):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-c:v", "copy", "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=60,aresample=48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True); I, P = measure(out)
            if abs(I + 15) < .15: break
            g += -15 - I
        print(f"{out}\n길이 {TOTAL:.2f}초 / {I} LUFS / 최대 {P} dBTP / 입 바뀜 초당 최대 {max(sum(MO[j] != MO[j + 1] for j in range(q, min(NF - 1, q + 30))) for q in range(NF - 30))}번")

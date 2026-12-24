# -*- coding: utf-8 -*-
# 아이콘 연출 (1210-01 3종 + 1211-01 새 3종: qrscan·allow·credit) — 팁마다 다른 방식, 이전 편과 겹치지 않게 새로 그림
#  callback : 빨간 수화기가 뚝 떨어져 나감 → 초록 수화기가 올라와 울림 + "THE NUMBER YOU KNOW"
#  codeword : 암호 칸에 발자국이 하나씩 '톡톡' 찍힘 → 초록 테두리 + 체크 + "FAMILY CODE WORD"
#  redflag  : 말풍선 "Keep it secret…" → 빨간 깃발이 '푹' 꽂혀 펄럭임 + "RED FLAG"
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
XB = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
GREEN, RED, YELLOW, TEAL, INK, FACE = (46, 190, 100), (232, 52, 52), (255, 214, 0), (64, 205, 190), (20, 24, 28), (248, 250, 252)
SS = 2
_c = {}
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def pop(u): u = max(0.0, min(1.0, u)); return 1 - math.exp(-7 * u) * math.cos(11 * u)
def F(s): return ImageFont.truetype(XB, int(s))
def alpha(im, a):
    if a >= 1: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0.0, a)))); return im
def scale(im, k): return im.resize((max(2, round(im.width * k)), max(2, round(im.height * k))), Image.LANCZOS)
def put(dst, im, cx, cy, a=1.0):
    """가운데 좌표로 붙임(화면 밖은 잘라 냄)"""
    if a <= 0.004: return
    im = alpha(im, a); x, y = int(round(cx - im.width / 2)), int(round(cy - im.height / 2))
    x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, dst.width - x), min(im.height, dst.height - y)
    if x1 > x0 and y1 > y0: dst.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))
def ctext(d, cx, cy, t, f, fill):
    b = d.textbbox((0, 0), t, font=f); d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), t, font=f, fill=fill)
def shadowed(im, r=14, a=130):
    p = r * 3; o = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0))
    s = Image.new("RGBA", im.size, (0, 0, 0, 0)); s.putalpha(im.getchannel("A").point(lambda v: v * a // 255))
    o.alpha_composite(s, (p, p + r // 2)); o = o.filter(ImageFilter.GaussianBlur(r)); o.alpha_composite(im, (p, p)); return o
def cached(key, fn):
    if key not in _c: _c[key] = fn()
    return _c[key]

def pill(text, size, fill, fg=(255, 255, 255)):
    def mk():
        f = F(size * SS); w, h = int(f.getlength(text) + size * SS * 1.3), int(size * SS * 1.75)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((2, 2, w - 3, h - 3), radius=h // 2, fill=fill + (255,), outline=(0, 0, 0, 255), width=4 * SS)
        ctext(d, w / 2, h / 2, text, f, fg + (255,)); return shadowed(scale(im, 1 / SS), 10)
    return cached(("pill", text, size, fill), mk)

def stamp(text, size, ang=-9):
    def mk():
        f = F(size * SS); w, h = int(f.getlength(text) + size * SS * .8), int(size * SS * 1.45)
        im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((20, 20, w + 20, h + 20), radius=int(size * .4), fill=(255, 255, 255, 240), outline=RED + (255,), width=int(size * SS * .12))
        ctext(d, im.width / 2, im.height / 2, text, f, RED + (255,))
        return shadowed(scale(im.rotate(ang, resample=Image.BICUBIC, expand=True), 1 / SS), 12)
    return cached(("stamp", text, size, ang), mk)

def check(s):
    def mk():
        S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((0, 0, S - 1, S - 1), fill=GREEN + (255,), outline=(255, 255, 255, 255), width=S // 14)
        d.line([(S * .27, S * .53), (S * .44, S * .69), (S * .75, S * .35)], fill=(255, 255, 255, 255), width=int(S * .12), joint="curve")
        return scale(im, 1 / SS)
    return cached(("chk", s), mk)

def phone_btn(s, col, down):
    """동그란 통화 버튼. down=True면 끊기(수화기가 엎어진 모양)"""
    def mk():
        S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((2, 2, S - 3, S - 3), fill=col + (255,), outline=(255, 255, 255, 255), width=S // 18)
        h = Image.new("RGBA", (S, S), (0, 0, 0, 0)); hd = ImageDraw.Draw(h); w = (255, 255, 255, 255)
        hd.arc((S * .2, S * .34, S * .8, S * .94), 205, 335, fill=w, width=int(S * .12))
        for x in (.265, .735): hd.rounded_rectangle((S * (x - .085), S * .46, S * (x + .085), S * .63), radius=int(S * .04), fill=w)
        if not down: h = h.rotate(125, resample=Image.BICUBIC, center=(S * .5, S * .5))
        im.alpha_composite(h); return shadowed(scale(im, 1 / SS), 12)
    return cached(("ph", s, col, down), mk)

def paw(s, col=INK):
    def mk():
        S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = col + (255,)
        d.ellipse((S * .25, S * .45, S * .75, S * .88), fill=c)
        for x, y in ((.14, .36), (.36, .17), (.64, .17), (.86, .36)): d.ellipse((S * (x - .11), S * (y - .13), S * (x + .11), S * (y + .13)), fill=c)
        return scale(im, 1 / SS)
    return cached(("paw", s, col), mk)

DUR = {"callback": 3.0, "codeword": 2.9, "redflag": 2.9}
def popup(fr, kind, t, cx, cy):
    D = DUR[kind]
    if t < 0 or t > D: return
    out = 1 - ease((t - (D - .22)) / .22)
    if kind == "callback":
        if t < 1.15:
            r = phone_btn(230, RED, True); k = pop(t / .35); dy = 0; ang = 0
            if t > .7: u = t - .7; dy = 2600 * u * u; ang = -140 * u                                         # 뚝 떨어져 나감
            b = scale(r, .4 + .6 * k)
            if ang: b = b.rotate(ang, resample=Image.BICUBIC, expand=True)
            put(fr, b, cx, cy + dy, (1 if t > .1 else t / .1) * (1 - ease((t - .95) / .2)))
        if t > 1.0:
            u = t - 1.0; k = pop(u / .4); d = ImageDraw.Draw(fr, "RGBA")
            lay = Image.new("RGBA", (620, 620), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            for j in range(3):                                                                              # 울리는 물결
                q = (u * 1.1 + j / 3) % 1; r = 120 + 170 * q
                ld.ellipse((310 - r, 310 - r, 310 + r, 310 + r), outline=GREEN + (int(230 * (1 - q)),), width=9)
            put(fr, lay, cx, cy, out * ease(u / .3))
            b = scale(phone_btn(230, GREEN, False), .4 + .6 * k).rotate(9 * math.sin(u * 34) * (1 if (u % .9) < .5 else 0), resample=Image.BICUBIC)
            put(fr, b, cx, cy, out * ease(u / .1))
            if u > .35: put(fr, scale(pill("THE NUMBER YOU KNOW", 44, GREEN), .6 + .4 * pop((u - .35) / .35)), cx, cy + 205, out * ease((u - .35) / .1))
    elif kind == "codeword":
        ok = ease((t - 1.35) / .15); w, h = 700, 170
        im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        col = tuple(int(a + (b - a) * ok) for a, b in zip(INK, GREEN))
        d.rounded_rectangle((4, 4, w * SS - 5, h * SS - 5), radius=44 * SS, fill=FACE + (255,), outline=col + (255,), width=9 * SS)
        im = scale(im, 1 / SS)
        for i in range(4):
            u = t - (.35 + i * .23)
            if u > 0: put(im, scale(paw(96, tuple(int(a + (b - a) * ok) for a, b in zip((60, 66, 74), GREEN)) if ok in (0, 1) else INK), .3 + .7 * pop(u / .25)), 130 + i * 147, h / 2)
            elif i == sum(t > .35 + j * .23 for j in range(4)) and int(t * 5) % 2 == 0: ImageDraw.Draw(im).rectangle((126 + i * 147, 45, 132 + i * 147, 125), fill=(60, 66, 74, 255))
        put(fr, scale(shadowed(im), .5 + .5 * pop(t / .35)), cx, cy, out * ease(t / .1))
        if t > 1.4: put(fr, scale(check(120), .4 + .6 * pop((t - 1.4) / .3)), cx + w / 2 - 12, cy - h / 2 + 6, out)
        if t > 1.5: put(fr, scale(pill("FAMILY CODE WORD", 44, GREEN), .6 + .4 * pop((t - 1.5) / .3)), cx, cy + 165, out)
    else:
        def bub():
            w, h = 690, 190; im = Image.new("RGBA", (w * SS, (h + 60) * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.polygon([(110 * SS, (h - 12) * SS), (200 * SS, (h - 12) * SS), (90 * SS, (h + 52) * SS)], fill=(52, 58, 66, 255))
            d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=56 * SS, fill=(52, 58, 66, 255))
            ctext(d, w * SS / 2, h * SS / 2, "Keep it secret…", F(76 * SS), (255, 255, 255, 255)); return shadowed(scale(im, 1 / SS))
        sh = 10 * math.exp(-(t - .95) * 9) * math.sin(t * 80) if t > .95 else 0
        put(fr, scale(cached("bub", bub), .4 + .6 * pop(t / .4)), cx + sh, cy, out * ease(t / .1))
        if t > .8:
            u = t - .8; drop = (1 - ease(u / .15)) * -420; S = 300; im = Image.new("RGBA", (S * SS, S * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((40 * SS, 10 * SS, 54 * SS, 296 * SS), radius=7 * SS, fill=(240, 240, 244, 255), outline=INK + (255,), width=3 * SS)
            n = 16; top, bot = [], []
            for i in range(n + 1):                                                                          # 펄럭이는 천
                x = 54 + 215 * i / n; y = 11 * math.sin(i / n * 5.5 - u * 11) * (i / n)
                top.append((x * SS, (20 + y) * SS)); bot.append((x * SS, (160 + y) * SS))
            d.polygon(top + bot[::-1], fill=RED + (255,)); d.line(top + bot[::-1] + [top[0]], fill=INK + (255,), width=4 * SS)
            put(fr, shadowed(scale(im, 1 / SS), 8), cx + 420, cy - 60 + drop, out)
        if t > 1.15: put(fr, scale(pill("RED FLAG", 54, RED), .6 + .4 * pop((t - 1.15) / .3)), cx, cy + 175, out)

def sfx(sr, kind):
    rng = np.random.default_rng(len(kind)); o = np.zeros(int(sr * 3.2), np.float32)
    def add(t0, s): i = int(t0 * sr); s = s[:len(o) - i]; o[i:i + len(s)] += s.astype(np.float32)
    def T(d): return np.arange(int(sr * d)) / sr
    def tone(f, d, dec, a): x = T(d); return np.sin(2 * np.pi * f * x) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def swish(d, a): x = T(d); n = np.convolve(rng.standard_normal(len(x)), np.ones(6) / 6, "same"); return n * np.sin(np.pi * x / d) ** 2 * a
    def thud(a): x = T(.28); return np.sin(2 * np.pi * (140 * x - 110 * x ** 2)) * np.exp(-x * 16) * a * np.minimum(1, x / .003)
    add(0, swish(.22, .14))
    if kind == "callback":
        add(.68, tone(480, .16, 14, .16)); add(.82, tone(320, .25, 10, .16)); add(.85, swish(.3, .12))
        for r in (1.1, 2.0):
            for j in range(6): add(r + j * .07, tone(1250 if j % 2 else 1560, .09, 22, .10))
    elif kind == "codeword":
        for i in range(4): add(.35 + i * .23, tone(620 + i * 110, .12, 30, .2))
        add(1.4, tone(1180, .5, 7, .18)); add(1.5, tone(1770, .45, 8, .12))
    else:
        add(.1, tone(300, .3, 8, .1)); add(.93, thud(.5)); add(1.15, tone(620, .18, 11, .14)); add(1.32, tone(440, .3, 9, .14))
    return o


# ---- 1211-01 새 아이콘 3종 ----
#  qrscan : QR 카드가 '톡' 뜨고 폰 스캔 틀이 다가오며 빨간 선이 훑음 → 빨간 X가 '쾅' 그어짐 + "DON'T SCAN"
#  allow  : 권한 창(Allow / Don't Allow) → 발바닥 커서가 Allow로 다가가다 멈춤, Allow에 빨간 금지 도장 + Don't Allow 초록 반짝 + "NEVER TAP ALLOW"
#  credit : 비밀번호 칸 ●●●● 가 지워지고 새로 ✱✱✱✱✱✱ 채워지며 자물쇠 '딸깍' → 아래 보고서 카드가 올라와 돋보기가 훑고 체크 + "CHECK YOUR CREDIT"
DUR.update({"qrscan": 2.9, "allow": 3.0, "credit": 3.1})

def qr_card(s):
    def mk():
        S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, S - 1, S - 1), radius=S // 10, fill=FACE + (255,), outline=INK + (255,), width=S // 40)
        n = 11; m = S * .12; c = (S - 2 * m) / n; rng = np.random.default_rng(7)
        for i in range(n):
            for j in range(n):
                fin = (i < 3 and j < 3) or (i < 3 and j > n - 4) or (i > n - 4 and j < 3)
                if fin: on = True                                             # 모서리 세 곳은 꽉 찬 사각
                elif i in (3,) and j < 4 or j in (3,) and i < 4 or i == 3 and j > n - 5 or j == n - 4 and i < 4 or i == n - 4 and j < 4 or j == 3 and i > n - 5: on = False
                else: on = rng.random() < .48
                if on: d.rectangle((m + j * c, m + i * c, m + (j + 1) * c - 1, m + (i + 1) * c - 1), fill=INK + (255,))
        return shadowed(scale(im, 1 / SS), 12)
    return cached(("qr", s), mk)

def perm_box():
    def mk():
        w, h = 640, 330; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=40 * SS, fill=FACE + (255,), outline=INK + (255,), width=4 * SS)
        ctext(d, w * SS / 2, 70 * SS, "Allow access?", F(52 * SS), INK + (255,))
        d.rounded_rectangle((30 * SS, 140 * SS, (w - 30) * SS, 220 * SS), radius=26 * SS, fill=(40, 120, 240, 255))
        ctext(d, w * SS / 2, 180 * SS, "Allow", F(48 * SS), (255, 255, 255, 255))
        d.rounded_rectangle((30 * SS, 236 * SS, (w - 30) * SS, 310 * SS), radius=26 * SS, fill=(228, 231, 236, 255))
        ctext(d, w * SS / 2, 273 * SS, "Don't Allow", F(46 * SS), INK + (255,))
        return shadowed(scale(im, 1 / SS))
    return cached("perm", mk)

def no_sign(s):
    def mk():
        S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = S // 9
        d.ellipse((k // 2, k // 2, S - k // 2, S - k // 2), outline=RED + (255,), width=k)
        d.line([(S * .25, S * .25), (S * .75, S * .75)], fill=RED + (255,), width=k)
        return shadowed(scale(im, 1 / SS), 8)
    return cached(("no", s), mk)

def lock(s, openk):
    S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lift = int(S * .12 * openk)
    d.arc((S * .28, S * .06 - lift, S * .72, S * .56 - lift), 180, 360, fill=INK + (255,), width=int(S * .09))
    d.line([(S * .28 + S * .045, S * .31 - lift), (S * .28 + S * .045, S * .48)], fill=INK + (255,), width=int(S * .09))
    d.line([(S * .72 - S * .045, S * .31 - lift), (S * .72 - S * .045, S * .48 - lift)], fill=INK + (255,), width=int(S * .09))
    d.rounded_rectangle((S * .16, S * .44, S * .84, S * .94), radius=int(S * .08), fill=GREEN + (255,) if openk == 0 else YELLOW + (255,), outline=INK + (255,), width=int(S * .04))
    d.ellipse((S * .45, S * .6, S * .55, S * .7), fill=INK + (255,)); d.rectangle((S * .48, S * .66, S * .52, S * .8), fill=INK + (255,))
    return scale(im, 1 / SS)

def popup_1211(fr, kind, t, cx, cy):
    D = DUR[kind]
    if t < 0 or t > D: return
    out = 1 - ease((t - (D - .22)) / .22)
    if kind == "qrscan":
        put(fr, scale(qr_card(300), .4 + .6 * pop(t / .35)), cx, cy, out * ease(t / .1))
        if .35 < t < 1.3:                                                     # 폰 스캔 틀이 다가옴 + 빨간 선 훑기
            u = t - .35; k = ease(u / .3); S = 420; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); L = 70; w = 10
            for (x, y, sx, sy) in ((0, 0, 1, 1), (S, 0, -1, 1), (0, S, 1, -1), (S, S, -1, -1)):
                x0, y0 = x - sx * w / 2 * 0 + (sx * 5), y + sy * 5
                d.line([(x0, y0), (x0 + sx * L, y0)], fill=(255, 255, 255, 255), width=w); d.line([(x0, y0), (x0, y0 + sy * L)], fill=(255, 255, 255, 255), width=w)
            ly = 40 + (S - 80) * (.5 - .5 * math.cos(u * 7)); d.line([(30, ly), (S - 30, ly)], fill=RED + (230,), width=6)
            put(fr, shadowed(scale(im, 1.5 - .5 * k), 6), cx, cy, ease(u / .15) * (1 - ease((t - 1.15) / .15)))
        if t > 1.2:                                                           # 빨간 X '쾅'
            u = t - 1.2; S = 380; im = Image.new("RGBA", (S * SS, S * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q1, q2 = ease(u / .12), ease((u - .1) / .12)
            d.line([(40 * SS, 40 * SS), ((40 + 300 * q1) * SS, (40 + 300 * q1) * SS)], fill=RED + (255,), width=34 * SS)
            if q2 > 0: d.line([(340 * SS, 40 * SS), ((340 - 300 * q2) * SS, (40 + 300 * q2) * SS)], fill=RED + (255,), width=34 * SS)
            sh = 9 * math.exp(-u * 10) * math.sin(u * 70)
            put(fr, shadowed(scale(im, 1 / SS), 8), cx + sh, cy, out)
        if t > 1.45: put(fr, scale(pill("DON'T SCAN", 56, RED), .6 + .4 * pop((t - 1.45) / .3)), cx, cy + 230, out)
    elif kind == "allow":
        b = perm_box(); put(fr, scale(b, .5 + .5 * pop(t / .35)), cx, cy, out * ease(t / .1))
        ay, ny = cy - b.height / 2 + 42 + 180 - 2, cy - b.height / 2 + 42 + 273   # 버튼 가운데(그림자 여백 42)
        if .4 < t:                                                            # 발바닥 커서가 다가오다 멈춤 → 뒤로 빠짐
            u = t - .4; k = ease(u / .45); back = ease((u - .75) / .25)
            px = cx + 360 - 250 * k + 140 * back; py = ay + 150 - 140 * k + 80 * back
            jit = 6 * math.sin(u * 60) * (1 if .45 < u < .75 else 0)
            put(fr, shadowed(paw(110, (240, 160, 90)), 6), px + jit, py, out * ease(u / .1))
        if t > 1.15:
            u = t - 1.15; put(fr, scale(no_sign(150), 1.8 - .8 * ease(u / .14)), cx, ay, out * ease(u / .08))
        if t > 1.45:
            u = t - 1.45; g = Image.new("RGBA", (600, 90), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((0, 0, 599, 89), radius=28, outline=GREEN + (int(255 * (.6 + .4 * math.sin(u * 12))),), width=9)
            put(fr, g, cx, ny, out)
        if t > 1.6: put(fr, scale(pill("NEVER TAP ALLOW", 50, RED), .6 + .4 * pop((t - 1.6) / .3)), cx, cy + b.height / 2 + 40, out)
    elif kind == "credit":
        w, h = 620, 150; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((4, 4, w * SS - 5, h * SS - 5), radius=40 * SS, fill=FACE + (255,), outline=INK + (255,), width=8 * SS)
        old = max(0, 4 - int(max(0, t - .3) / .09)); new = min(7, int(max(0, t - .75) / .07))
        dots = old if new == 0 else new; col = (150, 156, 166) if new == 0 else INK
        for i in range(dots): d.ellipse(((180 + i * 52) * SS, 55 * SS, (214 + i * 52) * SS, 89 * SS), fill=col + (255,))
        im = scale(im, 1 / SS); put(im, lock(110, 0 if t > 1.3 else 1), 85, h / 2)
        put(fr, scale(shadowed(im), .5 + .5 * pop(t / .35)), cx, cy - 95, out * ease(t / .1))
        if t > 1.3:
            u = t - 1.3; dw, dh = 360, 300; doc = Image.new("RGBA", (dw * SS, dh * SS), (0, 0, 0, 0)); dd = ImageDraw.Draw(doc)
            dd.rounded_rectangle((0, 0, dw * SS - 1, dh * SS - 1), radius=26 * SS, fill=FACE + (255,), outline=INK + (255,), width=6 * SS)
            for i in range(5): dd.rounded_rectangle((40 * SS, (50 + i * 46) * SS, ((300 if i % 2 else 240)) * SS, (66 + i * 46) * SS), radius=8 * SS, fill=(170, 176, 186, 255))
            doc = shadowed(scale(doc, 1 / SS)); rise = (1 - ease(u / .3)) * 160
            put(fr, doc, cx, cy + 190 + rise, out * ease(u / .15))
            if u > .3:                                                        # 돋보기가 줄을 훑음
                v = u - .3; mx = cx - 90 + 160 * math.sin(min(v, .9) / .9 * math.pi * 1.5); my = cy + 140 + 90 * min(1, v / .9)
                mg = Image.new("RGBA", (190 * SS, 190 * SS), (0, 0, 0, 0)); md = ImageDraw.Draw(mg)
                md.ellipse((10 * SS, 10 * SS, 120 * SS, 120 * SS), fill=(200, 230, 255, 90), outline=INK + (255,), width=12 * SS)
                md.line([(108 * SS, 108 * SS), (175 * SS, 175 * SS)], fill=INK + (255,), width=22 * SS)
                put(fr, shadowed(scale(mg, 1 / SS), 6), mx, my, out * (1 - ease((v - .95) / .15)))
            if u > 1.1: put(fr, scale(check(120), .4 + .6 * pop((u - 1.1) / .3)), cx + 170, cy + 60, out)
        if t > 1.55: put(fr, scale(pill("CHECK YOUR CREDIT", 46, GREEN), .6 + .4 * pop((t - 1.55) / .3)), cx, cy + 390, out)

_popup_old = popup
def popup(fr, kind, t, cx, cy):
    if kind in ("qrscan", "allow", "credit"): return popup_1211(fr, kind, t, cx, cy)
    return _popup_old(fr, kind, t, cx, cy)

_sfx_old = sfx
def sfx(sr, kind):
    if kind not in ("qrscan", "allow", "credit"): return _sfx_old(sr, kind)
    rng = np.random.default_rng(len(kind) + 3); o = np.zeros(int(sr * 3.3), np.float32)
    def add(t0, s): i = int(t0 * sr); s = s[:len(o) - i]; o[i:i + len(s)] += s.astype(np.float32)
    def T(d): return np.arange(int(sr * d)) / sr
    def tone(f, d, dec, a): x = T(d); return np.sin(2 * np.pi * f * x) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def swish(d, a): x = T(d); n = np.convolve(rng.standard_normal(len(x)), np.ones(6) / 6, "same"); return n * np.sin(np.pi * x / d) ** 2 * a
    def thud(a): x = T(.28); return np.sin(2 * np.pi * (140 * x - 110 * x ** 2)) * np.exp(-x * 16) * a * np.minimum(1, x / .003)
    def buzz(d, a): x = T(d); return np.sign(np.sin(2 * np.pi * 150 * x)) * np.exp(-x * 5) * a
    add(0, swish(.22, .14))
    if kind == "qrscan":
        add(.4, tone(1900, .08, 30, .12)); add(.5, tone(1900, .08, 30, .12)); add(.55, swish(.6, .06))
        add(1.2, thud(.5)); add(1.3, thud(.4)); add(1.22, buzz(.3, .05)); add(1.45, tone(500, .25, 9, .12))
    elif kind == "allow":
        add(.1, tone(880, .12, 18, .12)); add(1.15, thud(.55)); add(1.17, buzz(.35, .06)); add(1.45, tone(1320, .4, 8, .14)); add(1.6, tone(990, .3, 9, .1))
    else:
        for i in range(4): add(.3 + i * .09, tone(500 - i * 40, .05, 40, .1))
        for i in range(7): add(.75 + i * .07, tone(900 + i * 60, .06, 35, .11))
        add(1.3, tone(2400, .05, 60, .2)); add(1.32, thud(.25)); add(1.35, swish(.3, .1)); add(2.4, tone(1180, .5, 7, .16)); add(2.5, tone(1770, .45, 8, .11))
    return o

# ── 1215-01 새 3종 (aibuy·typeurl·cardshield) — 1210·1211 연출과 겹치지 않게 ──
#  aibuy     : 상품 카드 3장이 펼쳐짐 → 파란 AI 별 커서가 BUY 버튼으로 가다 '턱' 막힘 → 루미 발바닥이 직접 BUY 꾹 + 체크 + "YOU CLICK BUY"
#  typeurl   : 광고 배너(링크)가 떴다가 빨간 줄로 찢겨 사라짐 → 주소창에 한 글자씩 타자 + 커서 깜빡 → 자물쇠 + "TYPE IT YOURSELF"
#  cardshield: 파란 체크카드가 옆으로 밀려나고 금색 신용카드가 휙 뒤집혀 들어옴 → 방패가 '팅' 씌워짐 + "CREDIT, NOT DEBIT"
DUR.update({"aibuy": 2.95, "typeurl": 3.2, "cardshield": 3.1})
BLUE = (40, 120, 240)

def ai_star(s):
    def mk():
        S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2
        pts = []
        for i in range(8):
            r = S * (.48 if i % 2 == 0 else .16); a = math.pi / 4 * i - math.pi / 2; pts.append((c + r * math.cos(a), c + r * math.sin(a)))
        d.polygon(pts, fill=BLUE + (255,), outline=(255, 255, 255, 255)); return shadowed(scale(im, 1 / SS), 8)
    return cached(("aistar", s), mk)

def prod_card(col):
    def mk():
        w, h = 200, 250; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=28 * SS, fill=FACE + (255,), outline=INK + (255,), width=5 * SS)
        d.rounded_rectangle((22 * SS, 22 * SS, (w - 22) * SS, 150 * SS), radius=18 * SS, fill=col + (255,))
        d.rounded_rectangle((22 * SS, 170 * SS, 150 * SS, 188 * SS), radius=8 * SS, fill=(170, 176, 186, 255))
        d.rounded_rectangle((22 * SS, 202 * SS, 110 * SS, 222 * SS), radius=8 * SS, fill=(120, 126, 136, 255))
        return shadowed(scale(im, 1 / SS), 10)
    return cached(("prod", col), mk)

def buy_btn(pressed):
    def mk():
        w, h = 420, 120; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=60 * SS, fill=((30, 150, 80) if pressed else GREEN) + (255,), outline=INK + (255,), width=6 * SS)
        ctext(d, w * SS / 2, h * SS / 2, "BUY", F(64 * SS), (255, 255, 255, 255)); return shadowed(scale(im, 1 / SS), 10)
    return cached(("buy", pressed), mk)

def popup_1215(fr, kind, t, cx, cy):
    D = DUR[kind]
    if t < 0 or t > D: return
    out = 1 - ease((t - (D - .22)) / .22)
    if kind == "aibuy":
        cols = [(250, 170, 110), (120, 190, 240), (200, 160, 230)]
        for i, c in enumerate(cols):                                          # 상품 카드 3장이 부채꼴로 펼쳐짐
            u = t - i * .08; k = pop(u / .35)
            if u > 0: put(fr, scale(prod_card(c), .5 + .5 * k), cx + (i - 1) * 230 * ease(u / .3), cy - 120, out * ease(u / .1))
        bx, by = cx, cy + 130; pressed = t > 1.75
        if t > .3: put(fr, scale(buy_btn(pressed), (.6 + .4 * pop((t - .3) / .3)) * (.92 if 1.75 < t < 1.9 else 1)), bx, by, out)
        if .55 < t < 1.6:                                                     # AI 별 커서가 BUY로 가다 막힘(튕겨 나감)
            u = t - .55; k = ease(u / .5); hit = u > .5; bounce = ease((u - .5) / .3)
            px = cx + 380 - 330 * k + 150 * bounce; py = by - 230 + 200 * k - 120 * bounce
            put(fr, ai_star(110), px, py, out * (1 - ease((u - .85) / .2)))
            if hit: put(fr, scale(no_sign(130), 1.6 - .6 * ease((u - .5) / .12)), bx + 120, by - 40, (1 - ease((u - .85) / .2)))
        if t > 1.35:                                                          # 루미 발바닥이 직접 꾹
            u = t - 1.35; k = ease(u / .35); px, py = bx - 360 + 360 * k, by + 230 - 210 * k
            put(fr, shadowed(paw(120, (240, 160, 90)), 6), px, py, out * ease(u / .1))
        if t > 1.85: put(fr, scale(check(110), .4 + .6 * pop((t - 1.85) / .3)), bx + 250, by, out)
        if t > 2.0: put(fr, scale(pill("YOU CLICK BUY", 54, GREEN), .6 + .4 * pop((t - 2.0) / .3)), cx, by + 160, out)
    elif kind == "typeurl":
        if t < 1.25:                                                          # 광고 배너 → 빨간 줄로 찢김
            w, h = 600, 200; ad = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(ad)
            d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=30 * SS, fill=(255, 235, 90, 255), outline=INK + (255,), width=6 * SS)
            ctext(d, w * SS / 2, 70 * SS, "90% OFF!!", F(70 * SS), RED + (255,))
            d.rounded_rectangle((170 * SS, 118 * SS, 430 * SS, 178 * SS), radius=30 * SS, fill=BLUE + (255,))
            ctext(d, 300 * SS, 148 * SS, "TAP LINK", F(36 * SS), (255, 255, 255, 255)); ad = shadowed(scale(ad, 1 / SS), 10)
            a = ease(t / .1) * (1 - ease((t - 1.05) / .2)); put(fr, scale(ad, .5 + .5 * pop(t / .35)), cx, cy - 60 + 60 * ease((t - 1.05) / .2), a)
            if t > .7:
                u = t - .7; S = 520; im = Image.new("RGBA", (S * SS, 220 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                d.line([(20 * SS, 190 * SS), ((20 + 480 * ease(u / .15)) * SS, (190 - 160 * ease(u / .15)) * SS)], fill=RED + (255,), width=30 * SS)
                put(fr, shadowed(scale(im, 1 / SS), 6), cx, cy - 60, a)
        if t > 1.05:                                                          # 주소창에 직접 타자
            u = t - 1.05; txt = "the-store-you-know"; n = min(len(txt), int(u / .055)); w, h = 760, 130
            im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=65 * SS, fill=FACE + (255,), outline=INK + (255,), width=6 * SS)
            f = F(50 * SS); x0 = 130 * SS; d.text((x0, 30 * SS), txt[:n], font=f, fill=INK + (255,))
            if (u * 3) % 1 < .6 or n < len(txt): cx2 = x0 + f.getlength(txt[:n]) + 6 * SS; d.rectangle((cx2, 28 * SS, cx2 + 6 * SS, 100 * SS), fill=BLUE + (255,))
            im = shadowed(scale(im, 1 / SS), 10); put(im, lock(80, 0 if n == len(txt) else 1), 42 + 70, h / 2 + 42)
            put(fr, scale(im, .6 + .4 * pop(u / .35)), cx, cy + 40, out * ease(u / .1))
        if t > 2.15: put(fr, scale(pill("TYPE IT YOURSELF", 52, GREEN), .6 + .4 * pop((t - 2.15) / .3)), cx, cy + 200, out)
    elif kind == "cardshield":
        def card(col, label, fg):
            w, h = 400, 250; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=30 * SS, fill=col + (255,), outline=INK + (255,), width=6 * SS)
            d.rounded_rectangle((36 * SS, 70 * SS, 110 * SS, 125 * SS), radius=10 * SS, fill=(235, 200, 90, 255), outline=INK + (255,), width=3 * SS)
            d.text((36 * SS, 160 * SS), label, font=F(54 * SS), fill=fg + (255,)); return shadowed(scale(im, 1 / SS), 10)
        deb = cached("debit", lambda: card((70, 130, 230), "DEBIT", (255, 255, 255))); cre = cached("credit_c", lambda: card((230, 185, 60), "CREDIT", INK))
        if t < 1.3:                                                           # 체크카드가 나왔다가 옆으로 밀려남
            push = ease((t - .7) / .35); put(fr, scale(deb, .6 + .4 * pop(t / .35)), cx - 420 * push, cy, ease(t / .1) * (1 - push))
            if t > .55: put(fr, scale(no_sign(150), 1.5 - .5 * ease((t - .55) / .12)), cx - 420 * push + 150, cy - 90, 1 - push)
        if t > .75:                                                           # 신용카드가 휙 뒤집혀 들어옴
            u = t - .75; flip = ease(u / .4); sx = abs(math.cos((1 - flip) * math.pi / 2 * 1.0)) if flip < 1 else 1
            c = cre.resize((max(2, int(cre.width * max(.05, sx))), cre.height), Image.LANCZOS); put(fr, c, cx + 300 * (1 - ease(u / .3)), cy, out * ease(u / .1))
        if t > 1.35:                                                          # 방패
            u = t - 1.35; S = 200; im = Image.new("RGBA", (S * SS, S * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            pts = [(S * .5, S * .06), (S * .9, S * .2), (S * .84, S * .62), (S * .5, S * .94), (S * .16, S * .62), (S * .1, S * .2)]
            d.polygon([(x * SS, y * SS) for x, y in pts], fill=GREEN + (255,), outline=(255, 255, 255, 255))
            d.line([(S * .3 * SS, S * .5 * SS), (S * .45 * SS, S * .65 * SS), (S * .72 * SS, S * .36 * SS)], fill=(255, 255, 255, 255), width=int(S * .1 * SS), joint="curve")
            put(fr, scale(shadowed(scale(im, 1 / SS), 8), 1.8 - .8 * ease(u / .16)), cx + 170, cy - 110, out * ease(u / .08))
            if u < .5:
                ring = Image.new("RGBA", (500, 500), (0, 0, 0, 0)); r = 60 + 380 * ease(u / .5)
                ImageDraw.Draw(ring).ellipse((250 - r / 2, 250 - r / 2, 250 + r / 2, 250 + r / 2), outline=GREEN + (int(220 * (1 - u / .5)),), width=10)
                put(fr, ring, cx + 170, cy - 110)
        if t > 1.6: put(fr, scale(pill("CREDIT, NOT DEBIT", 50, GREEN), .6 + .4 * pop((t - 1.6) / .3)), cx, cy + 210, out)

_popup_1211 = popup
def popup(fr, kind, t, cx, cy):
    if kind in ("aibuy", "typeurl", "cardshield"): return popup_1215(fr, kind, t, cx, cy)
    return _popup_1211(fr, kind, t, cx, cy)

_sfx_1211 = sfx
def sfx(sr, kind):
    if kind not in ("aibuy", "typeurl", "cardshield"): return _sfx_1211(sr, kind)
    rng = np.random.default_rng(len(kind) + 11); o = np.zeros(int(sr * 3.4), np.float32)
    def add(t0, s): i = int(t0 * sr); s = s[:len(o) - i]; o[i:i + len(s)] += s.astype(np.float32)
    def T(d): return np.arange(int(sr * d)) / sr
    def tone(f, d, dec, a): x = T(d); return np.sin(2 * np.pi * f * x) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def swish(d, a): x = T(d); n = np.convolve(rng.standard_normal(len(x)), np.ones(6) / 6, "same"); return n * np.sin(np.pi * x / d) ** 2 * a
    def thud(a): x = T(.28); return np.sin(2 * np.pi * (140 * x - 110 * x ** 2)) * np.exp(-x * 16) * a * np.minimum(1, x / .003)
    def click(a): x = T(.03); return rng.standard_normal(len(x)) * np.exp(-x * 220) * a
    add(0, swish(.22, .14))
    if kind == "aibuy":
        for i in range(3): add(i * .08, tone(700 + i * 120, .08, 30, .08))
        add(.55, swish(.5, .05)); add(1.05, thud(.45)); add(1.07, tone(220, .2, 14, .08)); add(1.75, click(.35)); add(1.76, thud(.3)); add(1.85, tone(1320, .4, 8, .14)); add(2.0, tone(990, .3, 9, .1))
    elif kind == "typeurl":
        add(.7, swish(.18, .2)); add(.72, thud(.3))
        for i in range(18): add(1.05 + i * .055, click(.18 + .05 * (i % 2)))
        add(2.05, tone(2400, .05, 60, .18)); add(2.15, tone(1180, .45, 8, .14))
    else:
        add(.55, thud(.4)); add(.7, swish(.35, .14)); add(.75, swish(.4, .12)); add(1.35, tone(2600, .5, 6, .16)); add(1.38, tone(1950, .5, 7, .1)); add(1.6, tone(1180, .4, 8, .1))
    return o

# ── 1216-01 새 3종 (permoff·lookup·dlpass) — 지난 편 연출과 겹치지 않게 ──
#  permoff : 권한 판(카메라·연락처·위치) 스위치가 하나씩 초록→회색으로 '딸깍' 꺼짐 + "TURN THEM OFF"
#  lookup  : 산타 모자 앱 카드를 돋보기가 훑음 → 빨간 ? 가 초록 체크로, 빈 줄이 DEVELOPER 줄로 + "WHO MADE IT?"
#  dlpass  : 다운로드 화살표가 떨어지다 자물쇠에 '텅' 막힘 → 비밀번호 점 4개 채워짐 → 체크 + "PASSWORD FIRST"
DUR.update({"permoff": 3.0, "lookup": 3.1, "dlpass": 3.1})
GREY = (168, 174, 184)
def mix(a, b, k): return tuple(int(x + (y - x) * k) for x, y in zip(a, b))

def glyph(d, kind, x, y, s, col):
    """카메라·연락처·위치 그림 (x,y = 가운데, s = 크기, 이미 SS 곱한 값)"""
    c = col + (255,); w = FACE + (255,)
    if kind == "cam":
        d.rounded_rectangle((x - s * .5, y - s * .3, x + s * .5, y + s * .38), radius=int(s * .12), fill=c); d.rounded_rectangle((x - s * .2, y - s * .44, x + s * .2, y - s * .2), radius=int(s * .06), fill=c)
        d.ellipse((x - s * .23, y - s * .19, x + s * .23, y + s * .27), fill=w); d.ellipse((x - s * .13, y - s * .09, x + s * .13, y + s * .17), fill=c)
    elif kind == "person":
        d.ellipse((x - s * .21, y - s * .46, x + s * .21, y - s * .04), fill=c); d.pieslice((x - s * .42, y + s * .02, x + s * .42, y + s * .86), 180, 360, fill=c)
    else:
        d.ellipse((x - s * .32, y - s * .48, x + s * .32, y + s * .16), fill=c); d.polygon([(x - s * .28, y + s * .0), (x + s * .28, y + s * .0), (x, y + s * .48)], fill=c); d.ellipse((x - s * .13, y - s * .29, x + s * .13, y - s * .03), fill=w)

def santa_icon(s):
    def mk():
        S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, S - 1, S - 1), radius=S // 5, fill=(120, 200, 235, 255), outline=INK + (255,), width=S // 32)
        d.polygon([(S * .22, S * .66), (S * .40, S * .24), (S * .62, S * .22), (S * .82, S * .46), (S * .70, S * .50), (S * .78, S * .66)], fill=RED + (255,))
        d.rounded_rectangle((S * .15, S * .62, S * .85, S * .80), radius=int(S * .09), fill=(255, 255, 255, 255)); d.ellipse((S * .70, S * .38, S * .90, S * .58), fill=(255, 255, 255, 255))
        return scale(im, 1 / SS)
    return cached(("santa", s), mk)

def popup_1216(fr, kind, t, cx, cy):
    D = DUR[kind]
    if t < 0 or t > D: return
    out = 1 - ease((t - (D - .22)) / .22)
    if kind == "permoff":
        w, h = 560, 372; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w * SS - 4, h * SS - 4), radius=44 * SS, fill=FACE + (255,), outline=INK + (255,), width=6 * SS)
        for i, g in enumerate(("cam", "person", "pin")):
            k = ease((t - (.75 + i * .42)) / .16); y = (70 + i * 116) * SS
            if i: d.line([(40 * SS, y - 58 * SS), ((w - 40) * SS, y - 58 * SS)], fill=(220, 224, 230, 255), width=3 * SS)
            glyph(d, g, 105 * SS, y, 84 * SS, mix(INK, GREY, k))
            d.rounded_rectangle((360 * SS, y - 38 * SS, 510 * SS, y + 38 * SS), radius=38 * SS, fill=mix(GREEN, GREY, k) + (255,))
            kx = (472 - 74 * k) * SS; d.ellipse((kx - 31 * SS, y - 31 * SS, kx + 31 * SS, y + 31 * SS), fill=(255, 255, 255, 255))
        put(fr, scale(shadowed(scale(im, 1 / SS)), .5 + .5 * pop(t / .35)), cx, cy, out * ease(t / .1))
        if t > 1.9: put(fr, scale(pill("TURN THEM OFF", 52, RED), .6 + .4 * pop((t - 1.9) / .3)), cx, cy + 232, out)
    elif kind == "lookup":
        ok = t > 1.75; w, h = 640, 250; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w * SS - 4, h * SS - 4), radius=44 * SS, fill=FACE + (255,), outline=(GREEN if ok else INK) + (255,), width=(9 if ok else 6) * SS)
        d.rounded_rectangle((240 * SS, 52 * SS, 560 * SS, 84 * SS), radius=14 * SS, fill=GREY + (255,))
        if ok: d.text((240 * SS, 116 * SS), "DEVELOPER", font=F(44 * SS), fill=INK + (255,)); d.rounded_rectangle((240 * SS, 182 * SS, 470 * SS, 206 * SS), radius=12 * SS, fill=GREEN + (255,))
        else:
            for x0, x1, y in ((240, 520, 122), (240, 440, 176)): d.rounded_rectangle((x0 * SS, y * SS, x1 * SS, (y + 26) * SS), radius=12 * SS, fill=(214, 218, 226, 255))
        im = scale(im, 1 / SS); put(im, santa_icon(164), 124, h / 2)
        put(fr, scale(shadowed(im), .5 + .5 * pop(t / .35)), cx, cy, out * ease(t / .1))
        bx, by = cx + w / 2 - 10, cy - h / 2 + 6
        if .35 < t <= 1.75:
            q = Image.new("RGBA", (120 * SS, 120 * SS), (0, 0, 0, 0)); qd = ImageDraw.Draw(q); qd.ellipse((2, 2, 120 * SS - 3, 120 * SS - 3), fill=RED + (255,), outline=(255, 255, 255, 255), width=8 * SS); ctext(qd, 60 * SS, 60 * SS, "?", F(84 * SS), (255, 255, 255, 255))
            put(fr, scale(scale(q, 1 / SS), .4 + .6 * pop((t - .35) / .3)), bx, by)
        if .5 < t < 2.0:                                                      # 돋보기가 왼쪽 위에서 글줄까지 훑음
            v = min(1, (t - .5) / 1.2); mg = cached("mag16", lambda: shadowed(scale(_mag(), 1 / SS), 6))
            put(fr, mg, cx - 190 + 400 * ease(v) + 22, cy - 40 + 60 * math.sin(v * math.pi * 2) + 22, ease((t - .5) / .12) * (1 - ease((t - 1.8) / .18)))
        if ok: put(fr, scale(check(124), .4 + .6 * pop((t - 1.75) / .3)), bx, by, out)
        if t > 1.95: put(fr, scale(pill("WHO MADE IT?", 54, GREEN), .6 + .4 * pop((t - 1.95) / .3)), cx, cy + 188, out)
    else:
        ok = t > 2.0; lx, ly = cx - 190, cy
        w, h = 700, 210; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); col = GREEN if ok else INK
        d.rounded_rectangle((3, 3, w * SS - 4, h * SS - 4), radius=50 * SS, fill=FACE + (255,), outline=col + (255,), width=(9 if ok else 6) * SS)
        for i in range(4):
            x, y = (290 + i * 100) * SS, h / 2 * SS; k = pop((t - (1.1 + i * .2)) / .25) if t > 1.1 + i * .2 else 0
            d.ellipse((x - 30 * SS, y - 30 * SS, x + 30 * SS, y + 30 * SS), outline=GREY + (255,), width=6 * SS)
            if k > 0: r = 30 * k * SS; d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))
        im = scale(im, 1 / SS); put(im, lock(150, 0), 130, h / 2 - 4)
        sh = 10 * math.exp(-(t - .72) * 9) * math.sin(t * 75) if t > .72 else 0
        put(fr, scale(shadowed(im), .5 + .5 * pop(t / .35)), cx + sh, cy + 40, out * ease(t / .1))
        if .3 < t < 1.25:                                                     # 화살표가 떨어지다 막혀 튕겨 오름
            u = t - .3; y = cy - 330 + 200 * min(1, u / .42) ** 2
            if u > .42: v = u - .42; y -= 90 * math.sin(min(1, v / .4) * math.pi / 2)
            put(fr, cached("dl16", lambda: shadowed(scale(_dl(), 1 / SS), 8)), cx - 220, y, ease(u / .08) * (1 - ease((u - .72) / .2)))
            if .42 < u < .8: put(fr, scale(no_sign(120), 1.6 - .6 * ease((u - .42) / .1)), cx - 60, cy - 150, 1 - ease((u - .65) / .15))
        if ok: put(fr, scale(check(124), .4 + .6 * pop((t - 2.0) / .3)), cx + w / 2 - 14, cy - h / 2 + 46, out)
        if t > 2.15: put(fr, scale(pill("PASSWORD FIRST", 52, GREEN), .6 + .4 * pop((t - 2.15) / .3)), cx, cy + 210, out)

def _mag():
    im = Image.new("RGBA", (220 * SS, 220 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(128 * SS, 128 * SS), (200 * SS, 200 * SS)], fill=INK + (255,), width=26 * SS); d.ellipse((8 * SS, 8 * SS, 150 * SS, 150 * SS), fill=(200, 230, 255, 80), outline=INK + (255,), width=14 * SS); return im
def _dl():
    im = Image.new("RGBA", (150 * SS, 170 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(52 * SS, 6 * SS), (98 * SS, 6 * SS), (98 * SS, 80 * SS), (142 * SS, 80 * SS), (75 * SS, 162 * SS), (8 * SS, 80 * SS), (52 * SS, 80 * SS)], fill=BLUE + (255,), outline=(255, 255, 255, 255), width=6 * SS); return im

_popup_1215b = popup
def popup(fr, kind, t, cx, cy):
    if kind in ("permoff", "lookup", "dlpass"): return popup_1216(fr, kind, t, cx, cy)
    return _popup_1215b(fr, kind, t, cx, cy)

_sfx_1215 = sfx
def sfx(sr, kind):
    if kind not in ("permoff", "lookup", "dlpass"): return _sfx_1215(sr, kind)
    rng = np.random.default_rng(len(kind) + 16); o = np.zeros(int(sr * 3.4), np.float32)
    def add(t0, s): i = int(t0 * sr); s = s[:len(o) - i]; o[i:i + len(s)] += s.astype(np.float32)
    def T(d): return np.arange(int(sr * d)) / sr
    def tone(f, d, dec, a): x = T(d); return np.sin(2 * np.pi * f * x) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def swish(d, a): x = T(d); n = np.convolve(rng.standard_normal(len(x)), np.ones(6) / 6, "same"); return n * np.sin(np.pi * x / d) ** 2 * a
    def thud(a): x = T(.28); return np.sin(2 * np.pi * (140 * x - 110 * x ** 2)) * np.exp(-x * 16) * a * np.minimum(1, x / .003)
    def click(a): x = T(.03); return rng.standard_normal(len(x)) * np.exp(-x * 220) * a
    add(0, swish(.22, .14))
    if kind == "permoff":
        for i in range(3): add(.75 + i * .42, click(.4)); add(.76 + i * .42, tone(760 - i * 150, .14, 24, .16))
        add(1.9, thud(.35)); add(1.92, tone(520, .3, 9, .1))
    elif kind == "lookup":
        add(.35, tone(420, .2, 12, .13)); add(.55, swish(.6, .08)); add(1.15, swish(.55, .07)); add(1.75, tone(1180, .45, 7, .16)); add(1.85, tone(1770, .45, 8, .11))
    else:
        add(.3, swish(.4, .12)); add(.72, thud(.55)); add(.73, tone(1500, .2, 18, .1))
        for i in range(4): add(1.1 + i * .2, tone(640 + i * 110, .1, 30, .16))
        add(2.0, tone(1320, .5, 7, .16)); add(2.1, tone(1980, .45, 8, .1))
    return o


# ── 1217-01 새 3종 (flipcard·register·receipt) — 지난 편 연출과 겹치지 않게 ──
#  flipcard : 카드가 빙글 뒤집힘 → 뒷면 삐뚤어진 바코드 스티커에 빨간 동그라미 + X → 옆으로 밀려나고 깨끗한 카드로 교체 + 체크 + "GRAB ANOTHER ONE"
#  register : 진열대의 회색 ? 카드들이 흐려짐 → 계산대 쪽 카드에 초록 체크 → 자물쇠 달린 브라우저 창이 올라옴 + "REGISTER OR STORE SITE"
#  receipt  : 영수증이 아래에서 위로 인쇄 → 카드 옆에 클립으로 붙음 → 전화 버튼이 울림 + "KEEP BOTH" → "REPORT IT FAST"
DUR.update({"flipcard": 5.4, "register": 3.8, "receipt": 4.8})
GOLD = (245, 190, 60)

def gcard(side, w=400, h=260):
    """선물카드. side: front=금색+리본, bad=뒷면(긁힌 PIN 띠+덧붙은 바코드 스티커), good=깨끗한 뒷면, grey=회색 ?"""
    def mk():
        im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R = lambda a, b, c, e: (a * SS * w / 400, b * SS * h / 260, c * SS * w / 400, e * SS * h / 260)
        base = {"front": GOLD, "bad": (236, 226, 206), "good": (236, 226, 206), "grey": GREY}[side]
        d.rounded_rectangle((3, 3, w * SS - 4, h * SS - 4), radius=30 * SS, fill=base + (255,), outline=INK + (255,), width=6 * SS)
        if side == "front":
            d.rectangle(R(178, 6, 222, 254), fill=RED + (255,)); d.rectangle(R(6, 108, 394, 152), fill=RED + (255,))
            d.ellipse(R(112, 74, 200, 130), outline=RED + (255,), width=16 * SS); d.ellipse(R(200, 74, 288, 130), outline=RED + (255,), width=16 * SS); d.ellipse(R(180, 104, 220, 144), fill=(190, 30, 30, 255))
        elif side == "grey": ctext(d, w * SS / 2, h * SS / 2, "?", F(h * .62 * SS), (255, 255, 255, 255))
        else:
            d.rounded_rectangle(R(36, 40, 250, 88), radius=8 * SS, fill=(176, 182, 192, 255))
            if side == "bad":                                                  # 찢긴 PIN 가림막
                d.polygon([(x * SS * w / 400, y * SS * h / 260) for x, y in ((150, 40), (172, 56), (160, 66), (182, 88), (250, 88), (250, 40))], fill=base + (255,))
                for x in (186, 206, 226): d.ellipse(R(x, 58, x + 12, 70), fill=INK + (255,))
            else:
                for x in range(36, 250, 18): d.line(R(x, 88, x + 14, 40), fill=(206, 210, 218, 255), width=4 * SS)
            bar = Image.new("RGBA", (210 * SS, 96 * SS), (255, 255, 255, 255)); b = ImageDraw.Draw(bar); rg = np.random.default_rng(3); x = 14
            while x < 190: q = int(rg.integers(3, 9)); b.rectangle((x * SS, 12 * SS, (x + q) * SS, 84 * SS), fill=INK + (255,)); x += q + int(rg.integers(4, 9))
            im.alpha_composite(bar.resize((int(210 * SS * w / 400), int(96 * SS * h / 260))), (int(150 * SS * w / 400), int(136 * SS * h / 260)))
            if side == "bad":
                b.rectangle((0, 0, 210 * SS - 1, 96 * SS - 1), outline=(150, 120, 40, 255), width=5 * SS)
                st = Image.new("RGBA", bar.size, (255, 240, 150, 255)); st = Image.blend(bar, st, .35).rotate(13, resample=Image.BICUBIC, expand=True)
                im.alpha_composite(st.resize((int(st.width * w / 400), int(st.height * h / 260))), (int(136 * SS * w / 400), int(104 * SS * h / 260)))
        return shadowed(scale(im, 1 / SS), 10)
    return cached(("gcard", side, w, h), mk)

def browser_lock():
    def mk():
        w, h = 470, 290; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w * SS - 4, h * SS - 4), radius=30 * SS, fill=FACE + (255,), outline=INK + (255,), width=6 * SS)
        for i, c in enumerate((RED, YELLOW, GREEN)): d.ellipse(((24 + i * 34) * SS, 24 * SS, (46 + i * 34) * SS, 46 * SS), fill=c + (255,))
        d.rounded_rectangle((136 * SS, 16 * SS, 446 * SS, 54 * SS), radius=19 * SS, fill=(224, 228, 234, 255)); d.line([(6 * SS, 70 * SS), ((w - 6) * SS, 70 * SS)], fill=INK + (255,), width=4 * SS)
        im = scale(im, 1 / SS); put(im, lock(150, 0), 120, 176); put(im, scale(gcard("front", 200, 130), .95), 320, 180); return shadowed(im, 10)
    return cached("brlock", mk)

def rcpt():
    def mk():
        w, h = 210, 400; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); n = 7; z = w / n
        pts = [(0, 14)] + [((i + .5 * (j == 0)) * z if j == 0 else (i + 1) * z, 0 if j == 0 else 14) for i in range(n) for j in (0, 1)]
        pts += [(w, h - 14)] + [(w - (i + .5 * (j == 0)) * z if j == 0 else w - (i + 1) * z, h if j == 0 else h - 14) for i in range(n) for j in (0, 1)]
        pts = [(min(w - 1, max(0, x)) * SS, min(h - 1, y) * SS) for x, y in pts]; d.polygon(pts, fill=(255, 255, 255, 255)); d.line(pts + [pts[0]], fill=INK + (255,), width=4 * SS)
        for i in range(6): y = 44 + i * 40; d.rounded_rectangle((26 * SS, y * SS, (110 if i % 2 else 130) * SS, (y + 14) * SS), radius=6 * SS, fill=GREY + (255,)); d.rounded_rectangle((150 * SS, y * SS, 184 * SS, (y + 14) * SS), radius=6 * SS, fill=GREY + (255,))
        d.line([(24 * SS, 290 * SS), (186 * SS, 290 * SS)], fill=INK + (255,), width=4 * SS); d.rounded_rectangle((26 * SS, 312 * SS, 184 * SS, 346 * SS), radius=8 * SS, fill=GREEN + (255,)); return scale(im, 1 / SS)
    return cached("rcpt", mk)

def clip_pin():
    def mk():
        im = Image.new("RGBA", (90 * SS, 170 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for c, k in (((255, 255, 255), 20), (BLUE, 11)):
            for x0, y0, x1, y1 in ((12, 12, 78, 158), (28, 44, 62, 130)): d.rounded_rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), radius=(x1 - x0) // 2 * SS, outline=c + (255,), width=k * SS)
        return shadowed(scale(im, 1 / SS), 5)
    return cached("clip17", mk)

def popup_1217(fr, kind, t, cx, cy):
    D = DUR[kind]
    if t < 0 or t > D: return
    out = 1 - ease((t - (D - .22)) / .22)
    if kind == "flipcard":
        go = ease((t - 3.45) / .35)                                           # 조작된 카드는 왼쪽으로 밀려남
        if go < 1:
            k = ease((t - .35) / .5); c = math.cos(k * math.pi); im = gcard("front" if c > 0 else "bad"); sx = max(.04, abs(c))
            im = im.resize((max(2, int(im.width * sx)), im.height), Image.LANCZOS) if sx < .995 else im
            sh = 8 * math.exp(-(t - 2.4) * 9) * math.sin(t * 75) if t > 2.4 else 0; x = cx - 560 * go + sh
            put(fr, scale(im, 1.12 * (.5 + .5 * pop(t / .35))), x, cy, out * ease(t / .1) * (1 - go))
            if t > 1.6:                                                       # 스티커에 빨간 동그라미
                q = ease((t - 1.6) / .3); r = Image.new("RGBA", (380 * SS, 250 * SS), (0, 0, 0, 0)); ImageDraw.Draw(r).arc((12 * SS, 12 * SS, 368 * SS, 238 * SS), -100, -100 + 360 * q, fill=RED + (255,), width=14 * SS)
                put(fr, shadowed(scale(r, 1 / SS), 6), x + 62, cy + 52, 1 - go)
            if t > 2.4:
                u = t - 2.4; s = 150; X = Image.new("RGBA", (s * SS, s * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(X)
                for (a, b), (e, f) in (((22, 22), (128, 128)), ((128, 22), (22, 128))): d.line([(a * SS, b * SS), (e * SS, f * SS)], fill=RED + (255,), width=28 * SS)
                put(fr, scale(shadowed(scale(X, 1 / SS), 8), 1.8 - .8 * ease(u / .13)), x + 215, cy - 125, (1 - go) * ease(u / .06))
        if t > 3.5:
            u = t - 3.5; put(fr, scale(gcard("good"), 1.12), cx + 520 * (1 - ease(u / .35)), cy, out * ease(u / .12))
            if u > .4: put(fr, scale(check(140), .4 + .6 * pop((u - .4) / .3)), cx + 215, cy - 125, out)
            if u > .5: put(fr, scale(pill("GRAB ANOTHER ONE", 52, GREEN), .6 + .4 * pop((u - .5) / .3)), cx, cy + 228, out)
    elif kind == "register":
        dim = ease((t - .75) / .25); up = ease((t - 1.75) / .35)              # 진열대 ? 카드 → 계산대 카드 → 브라우저
        for i in range(3):
            u = t - i * .09
            if u > 0: put(fr, scale(gcard("grey", 230, 150), .5 + .5 * pop(u / .35)), cx + (i - 1) * 250, cy - 150 - 60 * up, out * ease(u / .1) * (1 - .55 * dim) * (1 - up))
        if t > .75:
            u = t - .75; x = cx - 235 * up; put(fr, scale(gcard("front"), (.5 + .5 * pop(u / .35)) * (1 - .0 * up)), x, cy + 90 - 90 * up, out * ease(u / .1))
            if u > .4: put(fr, scale(check(130), .4 + .6 * pop((u - .4) / .3)), x + 175, cy - 25 - 90 * up, out)
        if t > 1.85: u = t - 1.85; put(fr, scale(browser_lock(), .92), cx + 250, cy + 170 * (1 - ease(u / .3)), out * ease(u / .15))
        if t > 2.2: put(fr, scale(pill("REGISTER OR STORE SITE", 48, GREEN), .6 + .4 * pop((t - 2.2) / .3)), cx, cy + 222, out)
    else:
        base = cy + 190; rc = rcpt(); q = ease((t - .25) / .85); hh = int(rc.height * q); j = ease((t - 1.2) / .3)
        put(fr, scale(gcard("front"), .5 + .5 * pop(t / .35)), cx - 150 + 40 * j, cy + 20, out * ease(t / .1))
        rx = cx + 225 - 50 * j
        if hh > 4: s = shadowed(rc.crop((0, 0, rc.width, hh)), 8); put(fr, s, rx, base - hh / 2 + 4, out)
        if t < 1.3:                                                           # 인쇄기 입구
            sl = Image.new("RGBA", (290, 44), (0, 0, 0, 0)); ImageDraw.Draw(sl).rounded_rectangle((0, 0, 289, 43), radius=20, fill=INK + (255,)); put(fr, sl, rx, base + 8, ease(t / .15) * (1 - ease((t - 1.1) / .2)))
        if t > 1.4: u = t - 1.4; put(fr, clip_pin(), cx + 78, cy - 120 - 150 * (1 - ease(u / .16)), out * ease(u / .08))
        if t > 1.55: put(fr, scale(pill("KEEP BOTH", 54, GREEN), .6 + .4 * pop((t - 1.55) / .3)), cx, cy + 262, out * (1 - ease((t - 2.45) / .15)))
        if t > 2.45:
            u = t - 2.45; lay = Image.new("RGBA", (460, 460), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            for i in range(3): p = (u * 1.1 + i / 3) % 1; r = 90 + 130 * p; ld.ellipse((230 - r, 230 - r, 230 + r, 230 + r), outline=RED + (int(230 * (1 - p)),), width=9)
            put(fr, lay, cx - 110, cy + 20, out); put(fr, scale(phone_btn(190, RED, False), .4 + .6 * pop(u / .35)).rotate(9 * math.sin(u * 34), resample=Image.BICUBIC), cx - 110, cy + 20, out * ease(u / .08))
            put(fr, scale(pill("REPORT IT FAST", 54, RED), .6 + .4 * pop((u - .1) / .3)), cx, cy + 262, out * ease((u - .1) / .1))

_popup_1216b = popup
def popup(fr, kind, t, cx, cy):
    if kind in ("flipcard", "register", "receipt"): return popup_1217(fr, kind, t, cx, cy)
    return _popup_1216b(fr, kind, t, cx, cy)

_sfx_1216 = sfx
def sfx(sr, kind):
    if kind not in ("flipcard", "register", "receipt"): return _sfx_1216(sr, kind)
    rng = np.random.default_rng(len(kind) + 17); o = np.zeros(int(sr * 5.2), np.float32)
    def add(t0, s): i = int(t0 * sr); s = s[:len(o) - i]; o[i:i + len(s)] += s.astype(np.float32)
    def T(d): return np.arange(int(sr * d)) / sr
    def tone(f, d, dec, a): x = T(d); return np.sin(2 * np.pi * f * x) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def swish(d, a): x = T(d); n = np.convolve(rng.standard_normal(len(x)), np.ones(6) / 6, "same"); return n * np.sin(np.pi * x / d) ** 2 * a
    def thud(a): x = T(.28); return np.sin(2 * np.pi * (140 * x - 110 * x ** 2)) * np.exp(-x * 16) * a * np.minimum(1, x / .003)
    def click(a): x = T(.03); return rng.standard_normal(len(x)) * np.exp(-x * 220) * a
    add(0, swish(.22, .14))
    if kind == "flipcard":
        add(.35, swish(.5, .18)); add(1.6, swish(.3, .16)); add(2.4, thud(.5)); add(2.42, tone(220, .25, 12, .1)); add(3.45, swish(.4, .16)); add(3.9, tone(1180, .45, 7, .16)); add(4.0, tone(1770, .45, 8, .11))
    elif kind == "register":
        for i in range(3): add(i * .09, tone(420 - i * 40, .1, 26, .1))
        add(.75, swish(.25, .12)); add(1.15, tone(1180, .4, 8, .15)); add(1.8, swish(.35, .14)); add(2.2, tone(2400, .05, 60, .18)); add(2.22, thud(.25)); add(2.25, tone(1480, .4, 8, .12))
    else:
        for i in range(12): add(.25 + i * .07, click(.2)); add(.25 + i * .07, tone(190, .05, 40, .1))
        add(1.45, click(.45)); add(1.46, thud(.3)); add(1.55, tone(1180, .4, 8, .13))
        for r in (2.45, 3.25):
            for j in range(6): add(r + j * .07, tone(1250 if j % 2 else 1560, .09, 22, .1))
    return o


# ── 1221-01 새 3종 (nocash·hangup·searchscam) — 지난 편 연출과 겹치지 않게 ──
#  nocash     : 테이프 붙은 신발상자(금화) → 옆에서 택배 트럭이 달려옴 → 둘 위에 빨간 금지 표시가 '쾅' + "NEVER MAIL CASH"
#  hangup     : 빨간 경고창(느낌표 깜빡, 전화 아이콘 흔들림) → 빨간 끊기 버튼이 눌리며 경고창이 '팍' 접혀 사라짐 → 자물쇠 + ".gov" 주소창 + "FIND THE REAL NUMBER"
#  searchscam : 검색창에 "name + scam" 이 한 글자씩 → 빨간 경고 삼각형 결과 3줄이 차례로 → 신고 깃발이 꽂힘 + "REPORTFRAUD.FTC.GOV"
DUR.update({"nocash": 3.6, "hangup": 4.0, "searchscam": 4.2})
BOX = (196, 150, 98); TAPE = (150, 104, 60)

def shoebox(w=360, h=200):
    def mk():
        im = Image.new("RGBA", (w * SS, (h + 60) * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
        for i in range(9):                                                   # 상자 위로 삐죽 보이는 금화
            x = 40 + i * 34; d.ellipse(((x) * s, (22 + 10 * (i % 3)) * s, (x + 54) * s, (62 + 10 * (i % 3)) * s), fill=GOLD + (255,), outline=(170, 120, 20, 255), width=4 * s)
        d.rounded_rectangle((4 * s, 52 * s, (w - 4) * s, (h + 56) * s), radius=14 * s, fill=BOX + (255,), outline=INK + (255,), width=6 * s)
        d.rectangle((0, 44 * s, w * s, 86 * s), fill=(176, 132, 84, 255)); d.rectangle((0, 44 * s, w * s, 86 * s), outline=INK + (255,), width=6 * s)  # 뚜껑
        d.rectangle(((w / 2 - 22) * s, 40 * s, (w / 2 + 22) * s, (h + 58) * s), fill=TAPE + (235,))
        ctext(d, w / 2 * s, (h * .62 + 56) * s, "$", F(h * .5 * s), (255, 255, 255, 230))
        return shadowed(scale(im, 1 / SS), 10)
    return cached(("shoebox", w, h), mk)

def truck(w=330):
    def mk():
        h = int(w * .6); im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
        d.rounded_rectangle((6 * s, 10 * s, int(w * .66) * s, int(h * .74) * s), radius=16 * s, fill=FACE + (255,), outline=INK + (255,), width=6 * s)
        d.rounded_rectangle((int(w * .62) * s, int(h * .28) * s, (w - 6) * s, int(h * .74) * s), radius=20 * s, fill=BLUE + (255,), outline=INK + (255,), width=6 * s)
        d.rounded_rectangle((int(w * .72) * s, int(h * .36) * s, (w - 26) * s, int(h * .52) * s), radius=8 * s, fill=(200, 230, 255, 255), outline=INK + (255,), width=4 * s)
        d.rectangle((24 * s, int(h * .36) * s, int(w * .56) * s, int(h * .46) * s), fill=BOX + (255,))
        for x in (.2, .8):
            cx_ = w * x; d.ellipse(((cx_ - 34) * s, (h * .74 - 34) * s, (cx_ + 34) * s, (h * .74 + 34) * s), fill=INK + (255,)); d.ellipse(((cx_ - 14) * s, (h * .74 - 14) * s, (cx_ + 14) * s, (h * .74 + 14) * s), fill=GREY + (255,))
        return shadowed(scale(im, 1 / SS), 10)
    return cached(("truck", w), mk)

def warnwin(blink):
    w, h = 470, 330; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
    d.rounded_rectangle((3, 3, w * s - 4, h * s - 4), radius=26 * s, fill=(255, 238, 238, 255), outline=INK + (255,), width=6 * s)
    d.rounded_rectangle((3, 3, w * s - 4, 66 * s), radius=26 * s, fill=RED + (255,), outline=INK + (255,), width=6 * s); d.rectangle((9 * s, 40 * s, w * s - 10, 66 * s), fill=RED + (255,))
    ctext(d, (w - 40) * s, 34 * s, "x", F(40 * s), (255, 255, 255, 255))
    c = RED if blink else (255, 150, 150); d.polygon([(120 * s, 110 * s), (190 * s, 236 * s), (50 * s, 236 * s)], fill=c + (255,)); ctext(d, 120 * s, 190 * s, "!", F(80 * s), (255, 255, 255, 255))
    d.rounded_rectangle((226 * s, 130 * s, 440 * s, 216 * s), radius=43 * s, fill=(RED if blink else (200, 60, 60)) + (255,)); ctext(d, 333 * s, 173 * s, "CALL NOW", F(34 * s), (255, 255, 255, 255))
    for i in range(2): d.rounded_rectangle((50 * s, (262 + i * 26) * s, (420 - i * 120) * s, (276 + i * 26) * s), radius=6 * s, fill=(230, 180, 180, 255))
    return shadowed(scale(im, 1 / SS), 10)

def govbar(k):
    w, h = 560, 120; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
    d.rounded_rectangle((3, 3, w * s - 4, h * s - 4), radius=h * s // 2, fill=FACE + (255,), outline=INK + (255,), width=6 * s)
    im = scale(im, 1 / SS); put(im, lock(84, 0), 66, 60)
    t = "official .gov"[:max(0, int(round(13 * k)))]; d = ImageDraw.Draw(im); f = F(46)
    d.text((118, 33), t[:9], font=f, fill=INK + (255,))
    if len(t) > 9: d.text((118 + f.getlength(t[:9]), 33), t[9:], font=f, fill=GREEN + (255,))
    return shadowed(im, 10)

def searchbar(n):
    w, h = 620, 120; t = "name + scam"[:n]; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
    d.rounded_rectangle((3, 3, w * s - 4, h * s - 4), radius=h * s // 2, fill=FACE + (255,), outline=INK + (255,), width=6 * s)
    im = scale(im, 1 / SS); m = scale(_mag(), .3 / SS); put(im, m, 62, 60); d = ImageDraw.Draw(im); f = F(50)
    a = t[:7]; b = t[7:]; d.text((116, 30), a, font=f, fill=INK + (255,))
    if b: d.text((116 + f.getlength(a), 30), b, font=f, fill=RED + (255,))
    if n < 11 or True: x = 116 + f.getlength(t) + 4; d.rectangle((x, 30, x + 5, 92), fill=INK + (255,))
    return shadowed(im, 10)

def result_row(w=560):
    def mk():
        h = 86; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
        d.rounded_rectangle((3, 3, w * s - 4, h * s - 4), radius=20 * s, fill=FACE + (255,), outline=INK + (255,), width=5 * s)
        d.polygon([(48 * s, 14 * s), (82 * s, 72 * s), (14 * s, 72 * s)], fill=RED + (255,)); ctext(d, 48 * s, 52 * s, "!", F(40 * s), (255, 255, 255, 255))
        d.rounded_rectangle((104 * s, 22 * s, (w - 120) * s, 38 * s), radius=8 * s, fill=(232, 120, 120, 255)); d.rounded_rectangle((104 * s, 50 * s, (w - 220) * s, 64 * s), radius=7 * s, fill=GREY + (255,))
        return shadowed(scale(im, 1 / SS), 8)
    return cached(("rrow", w), mk)

def flag(wave_):
    im = Image.new("RGBA", (220 * SS, 260 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
    d.rounded_rectangle((20 * s, 10 * s, 36 * s, 250 * s), radius=8 * s, fill=INK + (255,))
    pts = [(36 + x, 20 + 14 * math.sin(x / 34 + wave_) * (x / 180)) for x in range(0, 181, 12)]
    pts += [(36 + x, 120 + 14 * math.sin(x / 34 + wave_) * (x / 180)) for x in range(180, -1, -12)]
    d.polygon([(x * s, y * s) for x, y in pts], fill=RED + (255,), outline=INK + (255,)); return shadowed(scale(im, 1 / SS), 8)

def popup_1221(fr, kind, t, cx, cy):
    D = DUR[kind]
    if t < 0 or t > D: return
    out = 1 - ease((t - (D - .22)) / .22)
    if kind == "nocash":
        put(fr, scale(shoebox(), .5 + .5 * pop(t / .35)), cx - 200, cy + 20, out * ease(t / .1))
        if t > .55: u = t - .55; put(fr, truck(), cx + 210 + 520 * (1 - ease(u / .45)), cy + 30 + 6 * math.sin(u * 40) * (1 - ease(u / .6)), out * ease(u / .1))
        if t > 1.25:
            u = t - 1.25; sh = 10 * math.exp(-u * 10) * math.sin(u * 70)
            put(fr, scale(no_sign(540), 1.7 - .7 * ease(u / .14)), cx + sh, cy + 20, out * ease(u / .06))
        if t > 1.5: put(fr, scale(pill("NEVER MAIL CASH", 58, RED), .6 + .4 * pop((t - 1.5) / .3)), cx, cy + 300, out)
    elif kind == "hangup":
        gone = ease((t - 1.55) / .22)
        if gone < 1:
            k = (.5 + .5 * pop(t / .35)) * (1 - gone); win = warnwin(int(t * 6) % 2 == 0)
            put(fr, scale(win, max(.02, k)), cx + 6 * math.sin(t * 50) * (t < 1.2), cy - 10, out * ease(t / .1))
        if t > .85:
            u = t - .85; press = .85 if 0.55 < u < .75 else 1.0
            put(fr, scale(phone_btn(170, RED, True), (.4 + .6 * pop(u / .3)) * press), cx + 200, cy + 170, out * (1 - ease((t - 2.0) / .2)))
        if t > 1.75:
            u = t - 1.75; put(fr, govbar(ease((u - .2) / .8)), cx, cy - 70 + 60 * (1 - ease(u / .3)), out * ease(u / .15))
        if t > 2.3: put(fr, scale(pill("FIND THE REAL NUMBER", 52, GREEN), .6 + .4 * pop((t - 2.3) / .3)), cx, cy + 75, out)
    else:
        n = int(min(11, max(0, (t - .3) / .07))); put(fr, scale(searchbar(n), .5 + .5 * pop(t / .35)), cx, cy - 150, out * ease(t / .1))
        for i in range(3):
            u = t - 1.2 - i * .18
            if u > 0: put(fr, result_row(), cx - 40 + 80 * (1 - ease(u / .2)), cy - 30 + i * 92, out * ease(u / .12))
        if t > 2.05: u = t - 2.05; put(fr, flag(u * 7), cx + 250, cy + 40 - 260 * (1 - ease(u / .16)), out * ease(u / .08))
        if t > 2.3: put(fr, scale(pill("REPORTFRAUD.FTC.GOV", 52, RED), .6 + .4 * pop((t - 2.3) / .3)), cx, cy + 270, out)

_popup_1217b = popup
def popup(fr, kind, t, cx, cy):
    if kind in ("nocash", "hangup", "searchscam"): return popup_1221(fr, kind, t, cx, cy)
    return _popup_1217b(fr, kind, t, cx, cy)

_sfx_1217 = sfx
def sfx(sr, kind):
    if kind not in ("nocash", "hangup", "searchscam"): return _sfx_1217(sr, kind)
    rng = np.random.default_rng(len(kind) + 21); o = np.zeros(int(sr * 4.4), np.float32)
    def add(t0, s): i = int(t0 * sr); s = s[:len(o) - i]; o[i:i + len(s)] += s.astype(np.float32)
    def T(d): return np.arange(int(sr * d)) / sr
    def tone(f, d, dec, a): x = T(d); return np.sin(2 * np.pi * f * x) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def swish(d, a): x = T(d); n = np.convolve(rng.standard_normal(len(x)), np.ones(6) / 6, "same"); return n * np.sin(np.pi * x / d) ** 2 * a
    def thud(a): x = T(.3); return np.sin(2 * np.pi * (140 * x - 110 * x ** 2)) * np.exp(-x * 14) * a * np.minimum(1, x / .003)
    def click(a): x = T(.03); return rng.standard_normal(len(x)) * np.exp(-x * 220) * a
    add(0, swish(.22, .14))
    if kind == "nocash":
        for i in range(4): add(.05 + i * .06, tone(2200 + 300 * i, .15, 30, .07))          # 금화 짤랑
        x = T(.5); add(.55, np.sin(2 * np.pi * 70 * x) * (.5 + .5 * np.sin(2 * np.pi * 9 * x)) * np.sin(np.pi * x / .5) * .12)   # 트럭 부릉
        add(1.25, thud(.6)); add(1.27, tone(196, .4, 7, .14)); add(1.5, tone(392, .3, 10, .08))
    elif kind == "hangup":
        for r in (0.15, .5, .85):
            for j in range(5): add(r + j * .05, tone(880 if j % 2 else 660, .05, 20, .09))         # 경고 삐삐
        add(1.4, click(.5)); add(1.42, tone(480, .2, 18, .14)); add(1.55, swish(.25, .16))          # 뚝 + 접힘
        for j in range(13): add(1.95 + j * .06, click(.12))                                         # 주소 입력
        add(2.3, tone(1180, .4, 8, .15)); add(2.4, tone(1770, .4, 9, .1))
    else:
        for j in range(11): add(.3 + j * .07, click(.16))
        for i in range(3): add(1.2 + i * .18, tone(740 - i * 90, .15, 20, .1))
        add(2.05, thud(.5)); add(2.1, swish(.3, .14)); add(2.3, tone(1180, .4, 8, .14))
    return o


# ── 1222-01 새 3종 (clonecall·traceback·private) — 지난 편 연출과 겹치지 않게 ──
#  clonecall : 'AI' 배지 단 휴대폰이 소리 물결을 내며 울림 → 말풍선 "What's our code word?" → 휴대폰 위에 '???'가 흔들리고 빨간 X '쾅' + "FAMILY CODE WORD"
#  traceback : 사진 카드(산·해)가 '톡' → 돋보기가 훑음 → 화살표가 휘어 원래 게시물 카드로 → 초록 체크 + "FIND THE ORIGINAL"
#  private   : 공개 영상 카드 3장(지구본 표시)이 둥둥 → 휴대폰 속으로 쏙 빨려 들어감 → 자물쇠가 '찰칵' 잠김 + "KEEP IT PRIVATE"
DUR.update({"clonecall": 3.6, "traceback": 3.6, "private": 3.4})
PURPLE = (150, 90, 235)

def aiphone(ring):
    w, h = 220, 380; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
    d.rounded_rectangle((3, 3, w * s - 4, h * s - 4), radius=40 * s, fill=INK + (255,))
    d.rounded_rectangle((16 * s, 30 * s, (w - 16) * s, (h - 30) * s), radius=24 * s, fill=(36, 42, 52, 255))
    for i in range(7):                                                      # 목소리 물결 막대
        x = 44 + i * 22; a = (.35 + .65 * abs(math.sin(ring * 9 + i * 1.3))) * 70
        d.rounded_rectangle((x * s, (190 - a) * s, (x + 12) * s, (190 + a) * s), radius=6 * s, fill=(120, 220, 255, 255))
    im = scale(im, 1 / SS); put(im, pill("AI", 34, PURPLE), w / 2, 318); return shadowed(im, 10)

def xmark(s):
    def mk():
        S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((0, 0, S - 1, S - 1), fill=RED + (255,), outline=(255, 255, 255, 255), width=S // 14)
        for a, b in (((.3, .3), (.7, .7)), ((.7, .3), (.3, .7))): d.line([(S * a[0], S * a[1]), (S * b[0], S * b[1])], fill=(255, 255, 255, 255), width=int(S * .12))
        return scale(im, 1 / SS)
    return cached(("xm", s), mk)

def qbubble():
    def mk():
        w, h = 560, 150; im = Image.new("RGBA", (w * SS, (h + 50) * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
        d.polygon([(380 * s, (h - 10) * s), (460 * s, (h - 10) * s), (480 * s, (h + 46) * s)], fill=(255, 255, 255, 255), outline=INK + (255,))
        d.rounded_rectangle((3, 3, w * s - 4, h * s - 4), radius=50 * s, fill=(255, 255, 255, 255), outline=INK + (255,), width=6 * s)
        d.polygon([(384 * s, (h - 18) * s), (456 * s, (h - 18) * s), (472 * s, (h + 30) * s)], fill=(255, 255, 255, 255))
        ctext(d, w * s / 2, h * s / 2, "What's our code word?", F(46 * s), INK + (255,)); return shadowed(scale(im, 1 / SS), 10)
    return cached("qbub22", mk)

def photo_card(w=320, h=240):
    def mk():
        im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
        d.rounded_rectangle((3, 3, w * s - 4, h * s - 4), radius=22 * s, fill=(255, 255, 255, 255), outline=INK + (255,), width=6 * s)
        d.rounded_rectangle((18 * s, 18 * s, (w - 18) * s, (h - 18) * s), radius=12 * s, fill=(160, 210, 250, 255))
        d.ellipse(((w - 110) * s, 36 * s, (w - 50) * s, 96 * s), fill=YELLOW + (255,))
        d.polygon([(18 * s, (h - 18) * s), (120 * s, 90 * s), (200 * s, (h - 18) * s)], fill=(70, 150, 90, 255)); d.polygon([(130 * s, (h - 18) * s), (220 * s, 120 * s), ((w - 18) * s, (h - 18) * s)], fill=(50, 120, 72, 255))
        return shadowed(scale(im, 1 / SS), 10)
    return cached(("photo", w, h), mk)

def post_card():
    def mk():
        w, h = 400, 330; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
        d.rounded_rectangle((3, 3, w * s - 4, h * s - 4), radius=26 * s, fill=FACE + (255,), outline=INK + (255,), width=6 * s)
        d.ellipse((22 * s, 20 * s, 82 * s, 80 * s), fill=TEAL + (255,)); d.rounded_rectangle((96 * s, 30 * s, 250 * s, 46 * s), radius=8 * s, fill=(120, 128, 140, 255)); d.rounded_rectangle((96 * s, 56 * s, 200 * s, 68 * s), radius=6 * s, fill=GREY + (255,))
        im = scale(im, 1 / SS); put(im, scale(photo_card(), .98), w / 2, 205); return shadowed(im, 10)
    return cached("post22", mk)

def globe(s):
    def mk():
        S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (255, 255, 255, 255); k = max(2, S // 16)
        d.ellipse((2, 2, S - 3, S - 3), fill=BLUE + (255,), outline=c, width=k)
        d.ellipse((S * .3, 4, S * .7, S - 5), outline=c, width=k); d.line([(S / 2, 4), (S / 2, S - 5)], fill=c, width=k)
        d.line([(4, S / 2), (S - 5, S / 2)], fill=c, width=k); d.arc((S * .08, S * .12, S * .92, S * .5), 200, 340, fill=c, width=k); d.arc((S * .08, S * .5, S * .92, S * .88), 20, 160, fill=c, width=k)
        return scale(im, 1 / SS)
    return cached(("globe", s), mk)

def vid_card(col):
    def mk():
        w, h = 230, 170; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
        d.rounded_rectangle((3, 3, w * s - 4, h * s - 4), radius=22 * s, fill=col + (255,), outline=INK + (255,), width=6 * s)
        d.polygon([(92 * s, 52 * s), (92 * s, 120 * s), (148 * s, 86 * s)], fill=(255, 255, 255, 255))
        im = scale(im, 1 / SS); put(im, globe(56), w - 26, 26); return shadowed(im, 8)
    return cached(("vcard", col), mk)

def phone22(w=250, h=420):
    def mk():
        im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
        d.rounded_rectangle((3, 3, w * s - 4, h * s - 4), radius=44 * s, fill=INK + (255,)); d.rounded_rectangle((16 * s, 34 * s, (w - 16) * s, (h - 34) * s), radius=26 * s, fill=(225, 236, 248, 255))
        return shadowed(scale(im, 1 / SS), 10)
    return cached(("ph22", w, h), mk)

def popup_1222(fr, kind, t, cx, cy):
    D = DUR[kind]
    if t < 0 or t > D: return
    out = 1 - ease((t - (D - .22)) / .22)
    if kind == "clonecall":
        lay = Image.new("RGBA", (640, 640), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for j in range(3):                                                  # 울리는 물결
            q = (t * 1.2 + j / 3) % 1; r = 150 + 150 * q; ld.ellipse((320 - r, 320 - r, 320 + r, 320 + r), outline=(120, 220, 255, int(200 * (1 - q))), width=8)
        put(fr, lay, cx - 150, cy + 30, out * ease(t / .2) * (1 - ease((t - 1.6) / .3)))
        sh = 9 * math.sin(t * 60) if 1.45 < t < 2.1 else 0
        put(fr, scale(aiphone(t), .5 + .5 * pop(t / .35)).rotate(5 * math.sin(t * 40) * (t < 1.2), resample=Image.BICUBIC), cx - 150 + sh, cy + 30, out * ease(t / .1))
        if t > .55: put(fr, scale(qbubble(), .5 + .5 * pop((t - .55) / .35)), cx + 195, cy - 250, out * ease((t - .55) / .1))
        if t > 1.35:
            u = t - 1.35; f = cached("qqq", lambda: pill("???", 64, (90, 96, 108)))
            put(fr, scale(f, .5 + .5 * pop(u / .3)), cx - 150 + 14 * math.sin(u * 30) * (1 - ease(u / .8)), cy - 215, out * ease(u / .1))
        if t > 1.9: u = t - 1.9; put(fr, scale(xmark(170), 1.8 - .8 * ease(u / .14)), cx + 150, cy + 40, out * ease(u / .06))
        if t > 2.15: put(fr, scale(pill("FAMILY CODE WORD", 56, GREEN), .6 + .4 * pop((t - 2.15) / .3)), cx, cy + 255, out)
    elif kind == "traceback":
        mv = ease((t - 1.45) / .4)
        put(fr, scale(photo_card(), (.5 + .5 * pop(t / .35)) * (1 - .25 * mv)), cx - 210 * mv, cy - 60 + 40 * mv, out * ease(t / .1))
        if .45 < t < 1.6:                                                   # 돋보기가 사진을 훑음
            u = t - .45; a = u * 5.5; put(fr, scale(_mag(), .48 / SS * 2), cx - 30 + 90 * math.cos(a), cy - 80 + 50 * math.sin(a), ease(u / .15) * (1 - ease((u - .95) / .2)))
        if t > 1.7:
            u = t - 1.7; lay = Image.new("RGBA", (520, 260), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); n = int(40 * ease(u / .4))
            pts = [(40 + 440 * i / 40, 200 - 150 * math.sin(math.pi * i / 40)) for i in range(n + 1)]
            if len(pts) > 1: ld.line(pts, fill=YELLOW + (255,), width=16, joint="curve")
            if n == 40: ld.polygon([(482, 214), (452, 176), (500, 178)], fill=YELLOW + (255,))
            put(fr, lay, cx, cy - 220, out)
        if t > 2.05:
            u = t - 2.05; put(fr, scale(post_card(), .5 + .5 * pop(u / .35)), cx + 200, cy - 20, out * ease(u / .1))
            if u > .35: put(fr, scale(check(110), .4 + .6 * pop((u - .35) / .3)), cx + 370, cy - 170, out)
        if t > 2.45: put(fr, scale(pill("FIND THE ORIGINAL", 56, GREEN), .6 + .4 * pop((t - 2.45) / .3)), cx, cy + 260, out)
    else:
        suck = ease((t - 1.15) / .45)
        put(fr, scale(phone22(), .5 + .5 * pop(t / .35)), cx, cy + 40, out * ease(t / .1))
        for i, (dx, dy, c) in enumerate(((-300, -230, (255, 150, 60)), (300, -200, PURPLE), (-280, 170, TEAL))):
            u = t - .2 - i * .18
            if u > 0 and suck < 1:
                bob = 10 * math.sin(u * 6 + i)
                put(fr, scale(vid_card(c), (.4 + .6 * pop(u / .3)) * (1 - .8 * suck)), cx + dx * (1 - suck), cy + 40 + (dy + bob) * (1 - suck), out * ease(u / .1) * (1 - suck))
        if t > 1.6:
            u = t - 1.6; ok = 1 - ease((u - .25) / .12)
            put(fr, scale(lock(190, ok), .5 + .5 * pop(u / .3)), cx, cy + 40 + (8 * math.sin(u * 60) * (1 - ease((u - .37) / .3)) if u > .37 else 0), out * ease(u / .1))
        if t > 2.05: put(fr, scale(pill("KEEP IT PRIVATE", 56, GREEN), .6 + .4 * pop((t - 2.05) / .3)), cx, cy + 300, out)

_popup_1221b = popup
def popup(fr, kind, t, cx, cy):
    if kind in ("clonecall", "traceback", "private"): return popup_1222(fr, kind, t, cx, cy)
    return _popup_1221b(fr, kind, t, cx, cy)

_sfx_1221 = sfx
def sfx(sr, kind):
    if kind not in ("clonecall", "traceback", "private"): return _sfx_1221(sr, kind)
    rng = np.random.default_rng(len(kind) + 22); o = np.zeros(int(sr * 4.0), np.float32)
    def add(t0, s): i = int(t0 * sr); s = s[:len(o) - i]; o[i:i + len(s)] += s.astype(np.float32)
    def T(d): return np.arange(int(sr * d)) / sr
    def tone(f, d, dec, a): x = T(d); return np.sin(2 * np.pi * f * x) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def swish(d, a): x = T(d); n = np.convolve(rng.standard_normal(len(x)), np.ones(6) / 6, "same"); return n * np.sin(np.pi * x / d) ** 2 * a
    def thud(a): x = T(.3); return np.sin(2 * np.pi * (140 * x - 110 * x ** 2)) * np.exp(-x * 14) * a * np.minimum(1, x / .003)
    def click(a): x = T(.03); return rng.standard_normal(len(x)) * np.exp(-x * 220) * a
    add(0, swish(.22, .14))
    if kind == "clonecall":
        x = T(1.2); add(.1, np.sin(2 * np.pi * (300 + 80 * np.sin(2 * np.pi * 7 * x)) * x) * np.sin(np.pi * x / 1.2) * .07)   # 기계 목소리 웅웅
        add(.55, tone(660, .12, 20, .1)); add(1.35, tone(300, .3, 9, .1)); add(1.42, tone(240, .3, 9, .08))
        add(1.9, thud(.6)); add(1.92, tone(196, .4, 7, .14)); add(2.15, tone(1180, .4, 8, .14)); add(2.25, tone(1770, .4, 9, .1))
    elif kind == "traceback":
        add(.45, swish(1.1, .1))
        for j in range(3): add(1.75 + j * .1, tone(900 + j * 200, .12, 20, .1))
        add(2.05, swish(.25, .14)); add(2.4, tone(1180, .4, 8, .15)); add(2.5, tone(1770, .4, 9, .1))
    else:
        for i in range(3): add(.2 + i * .18, tone(820 + i * 120, .12, 22, .09))
        x = T(.45); add(1.15, np.convolve(rng.standard_normal(len(x)), np.ones(8) / 8, "same") * np.sin(np.pi * x / .45) ** 2 * np.linspace(.05, .2, len(x)))   # 쏙
        add(1.95, click(.6)); add(1.96, tone(2400, .05, 60, .15)); add(1.98, thud(.3)); add(2.05, tone(1180, .4, 8, .14)); add(2.15, tone(1770, .4, 9, .1))
    return o

# ───────── 1223-01 새 3종 ─────────
#  gear273 : 톱니가 돌며 등장 → 초록 업데이트 화살표로 바뀜 → "27.3.1" 칸 + 체크
#  autosw  : 회색 스위치 → 딸깍 초록으로 켜짐 + "AUTO UPDATES ON"
#  hackpop : 떨리는 가짜 "HACKED!" 팝업 → 빨간 X가 쾅 → 위로 날아가 사라짐(얼굴을 안 가리게) + "CLOSE IT"
DUR.update({"gear273": 3.6, "autosw": 2.9, "hackpop": 3.0})
def gear(s, col=(96, 106, 120)):
    def mk():
        S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2; pts = []; n = 9
        for i in range(n):
            a = 2 * math.pi * i / n
            for r, da in ((.355, -.24), (.47, -.15), (.47, .15), (.355, .24)): pts.append((c + S * r * math.cos(a + da), c + S * r * math.sin(a + da)))
        d.polygon(pts, fill=col + (255,)); d.ellipse((S * .12, S * .12, S * .88, S * .88), fill=col + (255,))
        d.line(pts + pts[:2], fill=(255, 255, 255, 255), width=int(S * .028), joint="curve"); d.ellipse((S * .155, S * .155, S * .845, S * .845), fill=col + (255,))
        d.ellipse((S * .33, S * .33, S * .67, S * .67), fill=(255, 255, 255, 255)); d.ellipse((S * .39, S * .39, S * .61, S * .61), fill=INK + (255,))
        return scale(im, 1 / SS)
    return cached(("gear", s, col), mk)
def uparrow(s):
    def mk():
        S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = (255, 255, 255, 255)
        d.ellipse((2, 2, S - 3, S - 3), fill=GREEN + (255,), outline=w, width=S // 18)
        d.polygon([(S * .5, S * .19), (S * .77, S * .48), (S * .23, S * .48)], fill=w); d.rounded_rectangle((S * .41, S * .44, S * .59, S * .78), radius=int(S * .03), fill=w)
        return shadowed(scale(im, 1 / SS), 12)
    return cached(("upar", s), mk)
def verbox():
    def mk():
        w, h = 560, 200; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((4, 4, w * SS - 5, h * SS - 5), radius=46 * SS, fill=FACE + (255,), outline=GREEN + (255,), width=10 * SS)
        ctext(d, w * SS / 2, h * SS / 2, "27.3.1", F(128 * SS), INK + (255,)); return shadowed(scale(im, 1 / SS))
    return cached(("verbox",), mk)
def switch(k, w=430, h=220):
    kk = round(k, 2)
    def mk():
        im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = mix((150, 156, 166), GREEN, kk)
        d.rounded_rectangle((3, 3, w * SS - 4, h * SS - 4), radius=h * SS // 2, fill=c + (255,), outline=(255, 255, 255, 255), width=9 * SS)
        r = h / 2 - 26; x = h / 2 + (w - h) * kk
        d.ellipse(((x - r) * SS, 26 * SS, (x + r) * SS, (h - 26) * SS), fill=(255, 255, 255, 255)); return shadowed(scale(im, 1 / SS))
    return cached(("sw", kk, w, h), mk)
def hackwin():
    def mk():
        w, h = 660, 400; im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SS
        d.rounded_rectangle((3, 3, w * s - 4, h * s - 4), radius=34 * s, fill=FACE + (255,), outline=INK + (255,), width=8 * s)
        d.rounded_rectangle((8 * s, 8 * s, (w - 8) * s, 96 * s), radius=28 * s, fill=RED + (255,)); d.rectangle((8 * s, 60 * s, (w - 8) * s, 96 * s), fill=RED + (255,))
        for i in range(3): d.ellipse(((34 + i * 40) * s, 40 * s, (60 + i * 40) * s, 66 * s), fill=(255, 255, 255, 255))
        d.polygon([(330 * s, 112 * s), (392 * s, 216 * s), (268 * s, 216 * s)], fill=YELLOW + (255,), outline=INK + (255,)); ctext(d, 330 * s, 178 * s, "!", F(68 * s), INK + (255,))
        ctext(d, 330 * s, 300 * s, "HACKED!", F(124 * s), RED + (255,)); return shadowed(scale(im, 1 / SS))
    return cached(("hackwin",), mk)
def popup_1223(fr, kind, t, cx, cy):
    D = DUR[kind]
    if t < 0 or t > D: return
    out = 1 - ease((t - (D - .22)) / .22)
    if kind == "gear273":
        if t < 1.25: put(fr, scale(gear(330).rotate(-150 * t, resample=Image.BICUBIC), .3 + .7 * pop(t / .35)), cx, cy, ease(t / .1) * (1 - ease((t - 1.1) / .15)))
        if t > 1.1:
            u = t - 1.1; mv = ease((t - 2.0) / .25); bob = -16 * abs(math.sin(u * 7)) * (1 - mv)
            put(fr, scale(uparrow(300), (.3 + .7 * pop(u / .35)) * (1 - .38 * mv)), cx - 330 * mv, cy + bob, out * ease(u / .1))
        if t > 2.05:
            u = t - 2.05; put(fr, scale(verbox(), .5 + .5 * pop(u / .3)), cx + 80, cy, out * ease(u / .08))
            if u > .4: put(fr, scale(check(140), .4 + .6 * pop((u - .4) / .3)), cx + 365, cy - 90, out)
    elif kind == "autosw":
        k = ease((t - .75) / .16); put(fr, scale(switch(k), (.4 + .6 * pop(t / .35)) * (1 + .07 * math.sin(math.pi * min(1, max(0, (t - .75) / .3))))), cx, cy, out * ease(t / .1))
        if t > 1.0: put(fr, scale(pill("AUTO UPDATES ON", 60, GREEN), .6 + .4 * pop((t - 1.0) / .3)), cx, cy + 205, out * ease((t - 1.0) / .1))
    else:
        fall = max(0, t - 2.0); j = 1 if t < 1.25 else 0
        w = scale(hackwin(), .4 + .6 * pop(t / .3)); y = cy - 1700 * fall * fall; a = out * ease(t / .08) * (1 - ease((t - 2.45) / .25))
        lay = Image.new("RGBA", (900, 700), (0, 0, 0, 0)); put(lay, w, 450, 350)
        if t > 1.25: put(lay, scale(xmark(300), 1.8 - .8 * ease((t - 1.25) / .12)), 450, 370, ease((t - 1.25) / .05))
        if fall: lay = lay.rotate(-38 * fall, resample=Image.BICUBIC)
        put(fr, lay, cx + 9 * math.sin(t * 70) * j, y, a)
_popup_1222b = popup
def popup(fr, kind, t, cx, cy):
    if kind in ("gear273", "autosw", "hackpop"): return popup_1223(fr, kind, t, cx, cy)
    return _popup_1222b(fr, kind, t, cx, cy)
_sfx_1222 = sfx
def sfx(sr, kind):
    if kind not in ("gear273", "autosw", "hackpop"): return _sfx_1222(sr, kind)
    rng = np.random.default_rng(len(kind) + 23); o = np.zeros(int(sr * 4.0), np.float32)
    def add(t0, s): i = int(t0 * sr); s = s[:len(o) - i]; o[i:i + len(s)] += s.astype(np.float32)
    def T(d): return np.arange(int(sr * d)) / sr
    def tone(f, d, dec, a): x = T(d); return np.sin(2 * np.pi * f * x) * np.exp(-x * dec) * a * np.minimum(1, x / .004)
    def swish(d, a): x = T(d); return np.convolve(rng.standard_normal(len(x)), np.ones(12) / 12, "same") * np.sin(np.pi * x / d) ** 2 * a
    def click(a): x = T(.03); return np.convolve(rng.standard_normal(len(x)), np.ones(3) / 3, "same") * np.exp(-x * 200) * a
    def thud(a): x = T(.3); return np.sin(2 * np.pi * (150 * x - 110 * x ** 2)) * np.exp(-x * 14) * a * np.minimum(1, x / .003)
    add(0, swish(.2, .3))
    if kind == "gear273":
        for j in range(7): add(.1 + j * .13, click(.45)); add(.1 + j * .13, tone(1300, .03, 90, .1))        # 톱니 딸각딸각
        x = T(.3); add(1.1, np.sin(2 * np.pi * (420 * x + 900 * x ** 2)) * np.exp(-x * 7) * .22)              # 화살표 '슉' 올라감
        add(2.05, thud(.45)); add(2.45, tone(1180, .4, 8, .2)); add(2.55, tone(1770, .45, 8, .16))
    elif kind == "autosw":
        add(.76, click(1.0)); add(.77, tone(900, .06, 50, .25)); add(1.0, tone(1180, .4, 8, .2)); add(1.1, tone(1770, .45, 8, .16))
    else:
        for j in range(3): add(.05 + j * .32, tone(740, .15, 9, .13)); add(.2 + j * .32, tone(560, .15, 9, .13))   # 가짜 경보음
        add(1.25, thud(1.0)); add(1.26, tone(170, .4, 8, .22)); add(2.0, swish(.4, .3))
    return o

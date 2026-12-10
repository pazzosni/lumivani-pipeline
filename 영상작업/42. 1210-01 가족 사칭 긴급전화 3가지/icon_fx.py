# -*- coding: utf-8 -*-
# 아이콘 연출 (1210-01 가족 사칭 긴급전화) — 팁마다 다른 방식, 이전 편과 겹치지 않게 새로 그림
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

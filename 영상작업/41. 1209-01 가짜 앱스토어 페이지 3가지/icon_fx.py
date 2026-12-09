# 아이콘 연출 (1209-01 가짜 앱스토어 페이지) — 팁마다 서로 다른 방식, 1208-01(톱니·토글·폰 두 대)과 겹치지 않게
#  ad_x    : 배경 흐림. 'AD' 딱지 붙은 광고 카드(금화)가 옆에서 들어옴 → 빨간 X 도장 '쾅' → 카드가 휙 날아감 → 쇼핑백 스토어 아이콘이 내려와 초록 체크 + "USE THE REAL STORE"
#  address : 배경 흐림. 브라우저 주소창 카드(?????-app.???) → 돋보기가 왼→오 훑음 → 주소가 빨개지고 경고 세모 '띠링' + "NOT A REAL STORE"
#  cleanup : 배경 흐림. 금화 아이콘이 덜덜 흔들리다 휴지통으로 쏙(뚜껑 '탁') → 종이 딸랑딸랑 흔들리다 빗금 '슥' 그어지며 멈춤 + "ALERTS OFF"
#  install_button : 훅 전용 — 초록 INSTALL 버튼(코드로 그림)
#  효과음은 모두 직접 합성. 쓰는 법: area = popup(area, kind, t - T0) ; track += sfx(sr, kind) at T0
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
DUR = 2.3
GREEN, GRAY, RED, YELLOW, INK, FACE = (46, 190, 100), (150, 156, 164), (232, 52, 52), (255, 214, 0), (20, 24, 28), (245, 247, 250)
SS = 2
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def _pop(u): u = max(0.0, min(1.0, u)); return 1 - math.exp(-7 * u) * math.cos(11 * u)
def _f(s): return ImageFont.truetype(FONT, int(s))
def _ctext(d, cx, cy, t, f, fill):
    b = d.textbbox((0, 0), t, font=f); d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), t, font=f, fill=fill)
def _alpha(im, al):
    if al >= 1: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * max(0.0, al)))); return im
def _scale(im, k): return im.resize((max(2, round(im.width * k)), max(2, round(im.height * k))), Image.LANCZOS)
def _paste(out, im, x, y):
    x, y = int(round(x)), int(round(y)); W, H = out.size
    x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, W - x), min(im.height, H - y)
    if x1 <= x0 or y1 <= y0: return
    out.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))
def _pill(text, size, fill, fg=(255, 255, 255)):
    f = _f(size * SS); tw = f.getlength(text); bw, bh = int(tw + size * SS * 1.1), int(size * SS * 1.7)
    im = Image.new("RGBA", (bw + 12 * SS, bh + 12 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3 * SS, 3 * SS, bw + 9 * SS, bh + 9 * SS), radius=bh // 2, fill=fill + (255,), outline=(0, 0, 0, 255), width=3 * SS)
    _ctext(d, im.width / 2, im.height / 2, text, f, fg + (255,))
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
def _shadow(out, x, y, w, h, r=40, a=140):
    sh = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((40, 40, w + 40, h + 40), radius=r, fill=(0, 0, 0, a)); _paste(out, sh.filter(ImageFilter.GaussianBlur(18)), x - 30, y - 20)
_cache = {}

def check_badge(s):
    if ("chk", s) in _cache: return _cache[("chk", s)]
    S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, S - 1, S - 1), fill=GREEN + (255,), outline=(255, 255, 255, 255), width=S // 14)
    d.line([(S * .27, S * .53), (S * .44, S * .69), (S * .75, S * .35)], fill=(255, 255, 255, 255), width=int(S * .12), joint="curve")
    out = im.resize((s, s), Image.LANCZOS); _cache[("chk", s)] = out; return out

def gear(s, ang, col=GRAY):
    S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = cy = S / 2; R, r, n = S * .46, S * .36, 8
    pts = []
    for i in range(n * 4):
        a = math.radians(ang) + i * 2 * math.pi / (n * 4)
        rad = R if (i % 4) in (1, 2) else r
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    d.polygon(pts, fill=col + (255,), outline=INK + (255,))
    d.ellipse((cx - r * .95, cy - r * .95, cx + r * .95, cy + r * .95), fill=col + (255,))
    d.ellipse((cx - r * .42, cy - r * .42, cx + r * .42, cy + r * .42), fill=FACE + (255,), outline=INK + (255,), width=int(S * .02))
    return im.resize((s, s), Image.LANCZOS)

def phone(w, screen=(30, 34, 40)):
    key = ("ph", w, screen)
    if key in _cache: return _cache[key]
    W = w * SS; Hh = int(W * 1.95); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ow = max(4, W // 28)
    d.rounded_rectangle((0, 0, W - 1, Hh - 1), radius=int(W * .16), fill=(52, 56, 62, 255), outline=INK + (255,), width=ow)
    d.rounded_rectangle((W * .07, W * .07, W * .93, Hh - W * .07), radius=int(W * .11), fill=screen + (255,))
    d.rounded_rectangle((W * .36, W * .1, W * .64, W * .16), radius=int(W * .03), fill=(10, 10, 12, 255))
    out = im.resize((w, int(w * 1.95)), Image.LANCZOS); _cache[key] = out; return out

def padlock(w):
    """강철 자물쇠(훅용). 몸통 폭 w, 높이 약 1.25w."""
    if ("lock", w) in _cache: return _cache[("lock", w)]
    W = w * SS; Hh = int(W * 1.28); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sw = int(W * .13); sx0, sx1 = W * .2, W * .8; top = W * .02; by = Hh * .44
    d.arc((sx0, top, sx1, top + (sx1 - sx0)), 180, 360, fill=(120, 126, 134, 255), width=sw)
    d.rectangle((sx0, top + (sx1 - sx0) / 2, sx0 + sw, by + 10), fill=(120, 126, 134, 255))
    d.rectangle((sx1 - sw, top + (sx1 - sx0) / 2, sx1, by + 10), fill=(120, 126, 134, 255))
    d.arc((sx0 + sw * .25, top + sw * .25, sx1 - sw * .25, top + (sx1 - sx0) - sw * .25), 200, 260, fill=(225, 230, 236, 255), width=max(3, sw // 4))
    body = Image.new("RGBA", (W, int(Hh - by)), (0, 0, 0, 0)); bd = ImageDraw.Draw(body)
    for y in range(body.height):                              # 위가 밝고 아래가 어두운 금속
        c = int(214 - 90 * y / body.height); bd.line([(0, y), (W, y)], fill=(c, c + 4, c + 10, 255))
    m = Image.new("L", body.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, W - 1, body.height - 1), radius=int(W * .12), fill=255)
    im.paste(body, (0, int(by)), m)
    d.rounded_rectangle((0, by, W - 1, Hh - 1), radius=int(W * .12), outline=INK + (255,), width=max(4, W // 40))
    kx, ky = W / 2, by + (Hh - by) * .45
    d.ellipse((kx - W * .08, ky - W * .08, kx + W * .08, ky + W * .08), fill=(25, 27, 30, 255))
    d.polygon([(kx - W * .04, ky), (kx + W * .04, ky), (kx + W * .06, ky + W * .2), (kx - W * .06, ky + W * .2)], fill=(25, 27, 30, 255))
    d.line([(W * .08, by + W * .06), (W * .92, by + W * .06)], fill=(255, 255, 255, 120), width=max(2, W // 60))
    out = im.resize((w, int(w * 1.28)), Image.LANCZOS); _cache[("lock", w)] = out; return out

def stamp(text, size, col=RED):
    key = ("st", text, size)
    if key in _cache: return _cache[key]
    f = _f(size * SS); tw = f.getlength(text); pw, ph = int(tw + size * SS * .9), int(size * SS * 1.55)
    im = Image.new("RGBA", (pw + 20 * SS, ph + 20 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10 * SS, 10 * SS, pw + 10 * SS, ph + 10 * SS), radius=int(size * SS * .25), fill=(255, 255, 255, 235), outline=col + (255,), width=int(size * SS * .13))
    _ctext(d, im.width / 2, im.height / 2, text, f, col + (255,))
    im = im.rotate(8, resample=Image.BICUBIC, expand=True)
    out = im.resize((im.width // SS, im.height // SS), Image.LANCZOS); _cache[key] = out; return out

GOLD, GOLD_D, BLUE = (255, 196, 40), (196, 132, 10), (52, 120, 246)

def coin(s):
    key = ("coin", s)
    if key in _cache: return _cache[key]
    S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, S - 1, S - 1), fill=GOLD_D + (255,), outline=INK + (255,), width=max(2, S // 22))
    d.ellipse((S * .1, S * .1, S * .9, S * .9), fill=GOLD + (255,))
    d.ellipse((S * .24, S * .24, S * .76, S * .76), outline=GOLD_D + (255,), width=max(2, S // 16))
    d.arc((S * .16, S * .14, S * .6, S * .58), 200, 270, fill=(255, 245, 200, 255), width=max(2, S // 14))
    out = im.resize((s, s), Image.LANCZOS); _cache[key] = out; return out

def cherry(s):
    key = ("cherry", s)
    if key in _cache: return _cache[key]
    S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(S * .3, S * .62), (S * .55, S * .12)], fill=(60, 140, 50, 255), width=S // 16)
    d.line([(S * .72, S * .66), (S * .55, S * .12)], fill=(60, 140, 50, 255), width=S // 16)
    d.ellipse((S * .5, S * .02, S * .85, S * .2), fill=(80, 180, 70, 255))
    for cx, cy in ((S * .3, S * .7), (S * .72, S * .74)):
        r = S * .22; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(220, 30, 50, 255), outline=INK + (255,), width=S // 30)
        d.ellipse((cx - r * .55, cy - r * .6, cx - r * .15, cy - r * .2), fill=(255, 170, 170, 255))
    out = im.resize((s, s), Image.LANCZOS); _cache[key] = out; return out

def install_button(w):
    """훅용 초록 INSTALL 버튼. 폭 w, 높이 0.36w"""
    key = ("inst", w)
    if key in _cache: return _cache[key]
    W = w * SS; Hh = int(W * .36); im = Image.new("RGBA", (W, Hh + 16 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 12 * SS, W - 1, Hh + 12 * SS), radius=Hh // 2, fill=(20, 110, 60, 255))
    d.rounded_rectangle((0, 0, W - 1, Hh), radius=Hh // 2, fill=(40, 200, 110, 255), outline=INK + (255,), width=5 * SS)
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0))                # 윗부분 반사광은 따로 그려 겹침(직접 그리면 그 자리가 투명해짐)
    ImageDraw.Draw(hl).rounded_rectangle((Hh * .3, Hh * .1, W - Hh * .3, Hh * .38), radius=Hh // 6, fill=(255, 255, 255, 70))
    im.alpha_composite(hl); d = ImageDraw.Draw(im)
    _ctext(d, W / 2, Hh / 2 + 2 * SS, "INSTALL", _f(Hh * .46), (255, 255, 255, 255))
    out = im.resize((w, im.height // SS), Image.LANCZOS); _cache[key] = out; return out

def shopping_bag_icon(s):
    key = ("bag", s)
    if key in _cache: return _cache[key]
    S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, S - 1, S - 1), radius=int(S * .24), fill=BLUE + (255,), outline=INK + (255,), width=S // 26)
    d.rounded_rectangle((S * .26, S * .36, S * .74, S * .8), radius=int(S * .05), fill=(255, 255, 255, 255))
    d.arc((S * .36, S * .2, S * .64, S * .5), 180, 360, fill=(255, 255, 255, 255), width=S // 18)
    out = im.resize((s, s), Image.LANCZOS); _cache[key] = out; return out

def ad_card(w):
    key = ("adc", w)
    if key in _cache: return _cache[key]
    W = w * SS; Hh = int(W * .62); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, Hh - 1), radius=int(W * .07), fill=(120, 40, 170, 255), outline=INK + (255,), width=6 * SS)
    for i in range(5):                                            # 반짝이 줄
        x = W * (.1 + i * .2); d.line([(x, Hh * .1), (x + W * .05, Hh * .2)], fill=(255, 230, 120, 120), width=3 * SS)
    c = coin(int(w * .34)).resize((int(W * .34),) * 2, Image.LANCZOS); im.alpha_composite(c, (int(W * .1), int(Hh * .3)))
    ch = cherry(int(w * .34)).resize((int(W * .34),) * 2, Image.LANCZOS); im.alpha_composite(ch, (int(W * .54), int(Hh * .28)))
    tag = _pill("AD", 26 * SS // 2, YELLOW, (0, 0, 0)).resize((int(W * .2), int(W * .2 * .62)), Image.LANCZOS)
    im.alpha_composite(tag, (int(W * .04), int(W * .04)))
    out = im.resize((w, Hh // SS), Image.LANCZOS); _cache[key] = out; return out

def trash_can(w, lid):
    """휴지통. 뚜껑이 왼쪽 경첩으로 열림(lid 0~60도). 위에 w*0.9 여백 포함 → 붙일 때 y에서 PAD 만큼 빼기"""
    W = w * SS; Hh = int(W * 1.25); P = int(W * .9)
    im = Image.new("RGBA", (W, Hh + P), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(W * .1, P + Hh * .3), (W * .9, P + Hh * .3), (W * .8, P + Hh * .98), (W * .2, P + Hh * .98)], fill=(225, 60, 60, 255), outline=INK + (255,))
    for x in (.35, .5, .65): d.line([(W * x, P + Hh * .42), (W * x, P + Hh * .86)], fill=(150, 30, 30, 255), width=W // 22)
    lidim = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lidim)
    ld.rounded_rectangle((W * .02, P + Hh * .16, W * .98, P + Hh * .26), radius=W // 30, fill=(200, 45, 45, 255), outline=INK + (255,), width=W // 50)
    ld.rounded_rectangle((W * .38, P + Hh * .08, W * .62, P + Hh * .17), radius=W // 40, fill=(200, 45, 45, 255), outline=INK + (255,), width=W // 50)
    lidim = lidim.rotate(lid, resample=Image.BICUBIC, center=(W * .02, P + Hh * .26))
    im.alpha_composite(lidim, (0, 0))
    return im.resize((w, im.height // SS), Image.LANCZOS)
TRASH_PAD = 0.9

def bell(s, ang=0, slash=0.0):
    S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = (255, 205, 40) if slash <= 0 else tuple(int(255 + (150 - 255) * slash * (i < 3) if i < 3 else 0) for i in range(3))
    col = tuple(int(a + (b - a) * min(1, slash)) for a, b in zip((255, 205, 40), (150, 156, 164)))
    d.ellipse((S * .44, S * .06, S * .56, S * .18), fill=col + (255,), outline=INK + (255,), width=S // 40)
    d.pieslice((S * .2, S * .12, S * .8, S * .9), 180, 360, fill=col + (255,), outline=INK + (255,), width=S // 40)
    d.rectangle((S * .2, S * .5, S * .8, S * .72), fill=col + (255,))
    d.line([(S * .2, S * .5), (S * .2, S * .72)], fill=INK + (255,), width=S // 40); d.line([(S * .8, S * .5), (S * .8, S * .72)], fill=INK + (255,), width=S // 40)
    d.rounded_rectangle((S * .1, S * .7, S * .9, S * .8), radius=S // 30, fill=col + (255,), outline=INK + (255,), width=S // 40)
    d.ellipse((S * .43, S * .78, S * .57, S * .92), fill=col + (255,), outline=INK + (255,), width=S // 40)
    im = im.rotate(ang, resample=Image.BICUBIC, center=(S / 2, S * .12))
    if slash > 0:
        d = ImageDraw.Draw(im); k = min(1, slash)
        x0, y0, x1, y1 = S * .1, S * .1, S * .9, S * .92
        d.line([(x0, y0), (x0 + (x1 - x0) * k, y0 + (y1 - y0) * k)], fill=(255, 255, 255, 255), width=S // 9)
        d.line([(x0, y0), (x0 + (x1 - x0) * k, y0 + (y1 - y0) * k)], fill=(232, 52, 52, 255), width=S // 16)
    return im.resize((s, s), Image.LANCZOS)

def magnifier(s):
    key = ("mag", s)
    if key in _cache: return _cache[key]
    S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(S * .62, S * .62), (S * .95, S * .95)], fill=(90, 60, 40, 255), width=S // 8)
    d.ellipse((S * .05, S * .05, S * .7, S * .7), fill=(210, 235, 255, 70), outline=(60, 66, 74, 255), width=S // 16)
    d.arc((S * .15, S * .15, S * .5, S * .5), 200, 260, fill=(255, 255, 255, 220), width=S // 30)
    out = im.resize((s, s), Image.LANCZOS); _cache[key] = out; return out

def warn_tri(s):
    S = s * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(S / 2, S * .05), (S * .97, S * .92), (S * .03, S * .92)], fill=YELLOW + (255,), outline=INK + (255,))
    d.line([(S / 2, S * .05), (S * .97, S * .92), (S * .03, S * .92), (S / 2, S * .05)], fill=INK + (255,), width=S // 20)
    d.rounded_rectangle((S * .46, S * .3, S * .54, S * .66), radius=S // 40, fill=INK + (255,))
    d.ellipse((S * .45, S * .72, S * .55, S * .82), fill=INK + (255,))
    return im.resize((s, s), Image.LANCZOS)

def _bg(area, blur, k, dim=0.35):
    if k <= 0: return area
    b = area.filter(ImageFilter.GaussianBlur(blur * k))
    dark = Image.new("RGBA", area.size, (0, 0, 0, int(255 * dim * k)))
    b.alpha_composite(dark); return b

def popup(area, kind, t):
    if t < 0 or t > DUR: return area
    inn, out_ = ease(t / 0.2), 1 - ease((t - (DUR - 0.25)) / 0.25)
    k = inn * out_
    W, H = area.size; cx, cy = W / 2, H * .47
    res = _bg(area.convert("RGBA"), 14, k)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if kind == "ad_x":
        card = ad_card(520)
        if t < 1.0:
            u = ease(t / 0.35); x = cx - card.width / 2 + (1 - u) * 700; y = cy - card.height / 2 - 60
            rot = 0
            if t > 0.75:                                                     # X 도장 뒤 날아감
                v = ease((t - 0.75) / 0.25); x -= v * 900; y -= v * 120; rot = 25 * v
            cr = card.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else card
            _shadow(lay, int(x), int(y), card.width, card.height, r=36); _paste(lay, cr, x, y)
            if 0.4 <= t < 1.0:
                st = stamp("X", 150); sc = 1.8 - 0.8 * ease((t - 0.4) / 0.1)
                s2 = _scale(st, sc); _paste(lay, s2, x + card.width / 2 - s2.width / 2, y + card.height / 2 - s2.height / 2)
        if t >= 0.95:
            u = (t - 0.95) / 0.35; bag = _scale(shopping_bag_icon(260), 0.4 + 0.6 * _pop(u))
            by = cy - bag.height / 2 - 80 - (1 - ease(u)) * 200
            _shadow(lay, int(cx - bag.width / 2), int(by), bag.width, bag.height, r=50); _paste(lay, bag, cx - bag.width / 2, by)
            if t > 1.3:
                c = _scale(check_badge(120), 0.5 + 0.5 * _pop((t - 1.3) / .3)); _paste(lay, c, cx + 100 - c.width / 2, by - 10)
            if t > 1.4:
                p = _scale(_pill("USE THE REAL STORE", 40, GREEN), 0.6 + 0.4 * _pop((t - 1.4) / .3)); _paste(lay, p, cx - p.width / 2, cy + 120)
    elif kind == "address":
        bw, bh = 860, 130; x0 = cx - bw / 2; y0 = cy - bh / 2 - 60 + (1 - _pop(t / .35)) * 60
        bad = ease((t - 1.05) / 0.2)
        _shadow(lay, int(x0), int(y0), bw, bh, r=bh // 2)
        d = ImageDraw.Draw(lay)
        fill = tuple(int(a + (b - a) * bad) for a, b in zip(FACE, (255, 228, 228)))
        d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=bh // 2, fill=fill + (255,), outline=(INK if bad < .5 else RED) + (255,), width=7)
        # 자물쇠 대신 물음표 동그라미
        d.ellipse((x0 + 30, y0 + 30, x0 + 100, y0 + 100), fill=(GRAY if bad < .5 else RED) + (255,))
        _ctext(d, x0 + 65, y0 + 64, "?", _f(52), (255, 255, 255, 255))
        txt = "?????-app.???"; f = _f(64)
        tc = tuple(int(a + (b - a) * bad) for a, b in zip((60, 66, 74), RED))
        d.text((x0 + 130, y0 + bh / 2 - 38), txt, font=f, fill=tc + (255,))
        if 0.35 <= t < 1.2:                                              # 돋보기 훑기
            u = ease((t - 0.35) / 0.7); m = magnifier(230)
            _paste(lay, m, x0 + 60 + u * (bw - 260), y0 - 50 + math.sin(u * math.pi * 2) * 12)
        if t > 1.05:
            w_ = _scale(warn_tri(170), 0.5 + 0.5 * _pop((t - 1.05) / .3)); _paste(lay, w_, cx - w_.width / 2, y0 - 230)
        if t > 1.2:
            p = _scale(_pill("NOT A REAL STORE", 42, RED), 0.6 + 0.4 * _pop((t - 1.2) / .3)); _paste(lay, p, cx - p.width / 2, y0 + bh + 50)
    elif kind == "cleanup":
        tx, ty = cx + 170, cy - 60; can_w = 260
        if t < 1.05:
            lid = 0 if t < 0.25 else (60 * ease((t - 0.25) / 0.12) if t < 0.8 else 60 - 60 * ease((t - 0.8) / 0.1))
            can = trash_can(can_w, lid)
            ic = 170
            if t < 0.45: ix, iy = cx - 220 + math.sin(t * 60) * 8, cy - 140   # 덜덜
            else:
                u = ease((t - 0.45) / 0.35); ix = cx - 220 + (tx - (cx - 220)) * u; iy = cy - 140 - math.sin(u * math.pi) * 160 + (ty - (cy - 140)) * u
            sc = 1 - 0.7 * ease((t - 0.6) / 0.2)
            appi = Image.new("RGBA", (ic, ic), (0, 0, 0, 0)); ad = ImageDraw.Draw(appi)
            ad.rounded_rectangle((0, 0, ic - 1, ic - 1), radius=40, fill=(120, 40, 170, 255), outline=INK + (255,), width=6)
            appi.alpha_composite(coin(110), (30, 30))
            _shadow(lay, int(tx - can_w / 2), int(ty), can_w, can.height, r=30)
            if t < 0.8: _paste(lay, _scale(appi, sc), ix - ic * sc / 2, iy - ic * sc / 2)
            _paste(lay, can, tx - can_w / 2, ty - can_w * TRASH_PAD)
        if t >= 0.95:
            u = t - 0.95; b0 = 1.0 + 0.0
            ang = 22 * math.sin(u * 28) * math.exp(-u * 2.5) if u < 0.6 else 22 * math.sin(0.6 * 28) * math.exp(-1.5) * (1 - ease((u - 0.6) / 0.1))
            sl = ease((u - 0.6) / 0.25)
            b = _scale(bell(280, ang, sl), 0.5 + 0.5 * _pop(u / 0.3))
            _paste(lay, b, cx - b.width / 2, cy - b.height / 2 - 70)
            if u < 0.6:                                                  # 울림 선
                d = ImageDraw.Draw(lay)
                for s_ in (-1, 1):
                    for j in range(2):
                        r = 170 + j * 40 + (u * 200) % 40
                        d.arc((cx - r, cy - 70 - r, cx + r, cy - 70 + r), (200 if s_ < 0 else -20) , (240 if s_ < 0 else 20), fill=(255, 255, 255, 200), width=10)
            if t > 1.8:
                p = _scale(_pill("ALERTS OFF", 44, (40, 44, 52)), 0.6 + 0.4 * _pop((t - 1.8) / .3)); _paste(lay, p, cx - p.width / 2, cy + 120)
    res.alpha_composite(_alpha(lay, k))
    return res

def sfx(sr, kind):
    rng = np.random.default_rng({"ad_x": 11, "address": 12, "cleanup": 13}[kind])
    out = np.zeros(int(sr * DUR), np.float32)
    def add(t0, s):
        i = int(t0 * sr); s = s[:len(out) - i]; out[i:i + len(s)] += s
    def tone(f, dur, dec, amp=0.22): t = np.arange(int(sr * dur)) / sr; return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * amp).astype(np.float32)
    def swish(dur, amp=0.08): t = np.arange(int(sr * dur)) / sr; return (rng.standard_normal(len(t)) * np.sin(np.pi * t / dur) ** 2 * amp).astype(np.float32)
    def click(amp=0.35): t = np.arange(int(sr * 0.03)) / sr; return (rng.standard_normal(len(t)) * np.exp(-t * 260) * amp).astype(np.float32)
    def thud(amp=.4): t = np.arange(int(sr * .25)) / sr; return (np.sin(2 * np.pi * (150 * t - 120 * t ** 2)) * np.exp(-t * 18) * amp + rng.standard_normal(len(t)) * np.exp(-t * 90) * amp * .4).astype(np.float32)
    def ding(t0, f=1320): add(t0, tone(f, .5, 7, .2)); add(t0, tone(f * 1.5, .4, 9, .1))
    add(0, swish(.22))
    if kind == "ad_x":
        add(0.4, thud(.45)); add(0.75, swish(.25, .1)); add(0.95, swish(.2, .05)); ding(1.3, 1180)
    elif kind == "address":
        for i in range(6): add(0.4 + i * 0.12, tone(2400 + i * 90, .05, 40, .05))     # 훑는 '틱틱'
        add(1.05, tone(988, .14, 12, .14)); add(1.2, tone(740, .22, 10, .14))         # 경고 '띠-롱'
    else:
        for i in range(5): add(0.05 + i * 0.08, click(.12))                           # 덜덜
        add(0.45, swish(.3, .07)); add(0.9, thud(.35)); add(0.9, click(.4))            # 휴지통 '탁'
        for i in range(5): add(0.95 + i * 0.11, tone(2093 + (i % 2) * 300, .18, 18, .1))  # 딸랑딸랑
        add(1.55, swish(.15, .1)); add(1.8, tone(523, .3, 9, .12))                     # 빗금 '슥' + 낮은 '띵'
    return out

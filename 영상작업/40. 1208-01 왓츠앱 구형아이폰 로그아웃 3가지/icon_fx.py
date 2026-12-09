# 아이콘 연출 (1208-01 WhatsApp 구형 아이폰) — 팁마다 서로 다른 방식, 이전 편 연출 재사용 없음
#  update : 배경 흐림. 회색 톱니가 빙글 돌다 멈춤 → 아래 막대가 왼쪽→오른쪽으로 차오름 → 초록 체크 '딩' + "UPDATED"
#  toggle : 배경 약하게 흐림. 큰 토글이 회색 OFF → '딸깍' 초록 ON, 위에 도는 화살표 + "AUTO UPDATES ON"
#  family : 배경 흐림. 폰 두 대가 양옆에서 미끄러져 들어옴(왼쪽 작게 '나', 오른쪽 '부모님') → 차례로 초록 체크 '딩·딩'
#  lock   : 훅 전용 — 강철 자물쇠 그림(코드로 그림, 사진 아님)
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
    res = _bg(area.convert("RGBA"), 14 if kind != "toggle" else 8, k)
    if kind == "update":
        card_w, card_h = 520, 560
        x0, y0 = cx - card_w / 2, cy - card_h / 2 + (1 - _pop(t / .35)) * 60
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        _shadow(lay, int(x0), int(y0), card_w, card_h)
        ImageDraw.Draw(lay).rounded_rectangle((x0, y0, x0 + card_w, y0 + card_h), radius=46, fill=FACE + (255,), outline=INK + (255,), width=6)
        spin = 720 * ease(t / 0.9) if t < 0.9 else 720
        g = gear(260, spin); _paste(lay, g, cx - 130, y0 + 50)
        bx0, bx1, byy = x0 + 60, x0 + card_w - 60, y0 + 380
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((bx0, byy, bx1, byy + 46), radius=23, fill=(222, 226, 232, 255), outline=INK + (255,), width=4)
        fill = ease((t - 0.8) / 0.7)
        if fill > 0: d.rounded_rectangle((bx0 + 6, byy + 6, bx0 + 6 + (bx1 - bx0 - 12) * fill, byy + 40), radius=17, fill=(64, 150, 255, 255))
        if t > 1.5:
            c = _scale(check_badge(150), 0.5 + 0.5 * _pop((t - 1.5) / .3)); _paste(lay, c, cx + 120 - c.width / 2, y0 + 70 - c.height / 2 + 40)
            p = _scale(_pill("UPDATED", 40, GREEN), 0.6 + 0.4 * _pop((t - 1.55) / .3)); _paste(lay, p, cx - p.width / 2, byy + 70)
        res.alpha_composite(_alpha(lay, k))
    elif kind == "toggle":
        tw, th = 520, 250
        x0, y0 = cx - tw / 2, cy - th / 2 + (1 - _pop(t / .35)) * 60
        on = ease((t - 0.6) / 0.18)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _shadow(lay, int(x0), int(y0), tw, th, r=th // 2)
        col = tuple(int(GRAY[i] + (GREEN[i] - GRAY[i]) * on) for i in range(3))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((x0, y0, x0 + tw, y0 + th), radius=th // 2, fill=col + (255,), outline=INK + (255,), width=7)
        kr = th / 2 - 20; kx = x0 + th / 2 + (tw - th) * on
        d.ellipse((kx - kr, y0 + th / 2 - kr, kx + kr, y0 + th / 2 + kr), fill=(255, 255, 255, 255), outline=INK + (255,), width=5)
        # 위에 도는 화살표(자동 업데이트)
        ar = 70; ax, ay = cx, y0 - 120; ang = 360 * t
        d.arc((ax - ar, ay - ar, ax + ar, ay + ar), ang, ang + 140, fill=(255, 255, 255, 255), width=18)
        d.arc((ax - ar, ay - ar, ax + ar, ay + ar), ang + 180, ang + 320, fill=(255, 255, 255, 255), width=18)
        for a0 in (ang + 140, ang + 320):
            a = math.radians(a0); px, py = ax + ar * math.cos(a), ay + ar * math.sin(a)
            tx, ty = -math.sin(a), math.cos(a)
            d.polygon([(px + tx * 34, py + ty * 34), (px - ty * 22, py + tx * 22), (px + ty * 22, py - tx * 22)], fill=(255, 255, 255, 255))
        if t > 0.75:
            p = _scale(_pill("AUTO UPDATES ON", 40, GREEN), 0.6 + 0.4 * _pop((t - .75) / .3)); _paste(lay, p, cx - p.width / 2, y0 + th + 40)
        res.alpha_composite(_alpha(lay, k))
    elif kind == "family":
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for j, (side, delay, w_) in enumerate(((-1, 0.0, 230), (1, 0.12, 230))):
            u = ease((t - delay) / 0.35)
            ph = phone(w_)
            x = cx + side * 170 - ph.width / 2 + side * (1 - u) * 600
            y = cy - ph.height / 2
            _shadow(lay, int(x), int(y), ph.width, ph.height, r=36)
            _paste(lay, ph, x, y)
            tc = 0.75 + j * 0.45
            if t > tc:
                c = _scale(check_badge(150), 0.5 + 0.5 * _pop((t - tc) / .3))
                _paste(lay, c, x + ph.width / 2 - c.width / 2, y + ph.height * .45 - c.height / 2)
        if t > 1.35:
            for j, lab in enumerate(("YOU", "PARENTS")):
                p = _scale(_pill(lab, 34, (40, 44, 52)), 0.6 + 0.4 * _pop((t - 1.35 - j * .08) / .3))
                _paste(lay, p, cx + (-170 if j == 0 else 170) - p.width / 2, cy + 255)
        res.alpha_composite(_alpha(lay, k))
    return res

def sfx(sr, kind):
    rng = np.random.default_rng({"update": 1, "toggle": 2, "family": 3}[kind])
    out = np.zeros(int(sr * DUR), np.float32)
    def add(t0, s):
        i = int(t0 * sr); s = s[:len(out) - i]; out[i:i + len(s)] += s
    def tone(f, dur, dec, amp=0.22): t = np.arange(int(sr * dur)) / sr; return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * amp).astype(np.float32)
    def swish(dur, amp=0.08): t = np.arange(int(sr * dur)) / sr; return (rng.standard_normal(len(t)) * np.sin(np.pi * t / dur) ** 2 * amp).astype(np.float32)
    def click(amp=0.35): t = np.arange(int(sr * 0.03)) / sr; return (rng.standard_normal(len(t)) * np.exp(-t * 260) * amp).astype(np.float32)
    def ding(t0, f=1320): add(t0, tone(f, .5, 7, .2)); add(t0, tone(f * 1.5, .4, 9, .1))
    add(0, swish(.22))
    if kind == "update":
        for i in range(9): add(0.05 + i * 0.09, click(.18))                 # 톱니 도는 '다다닥'
        t = np.arange(int(sr * .7)) / sr                                     # 막대 차오르는 상승음
        add(0.8, (np.sin(2 * np.pi * (500 * t + 500 * t ** 2)) * .07 * np.minimum(1, t / .05)).astype(np.float32))
        ding(1.5)
    elif kind == "toggle":
        add(0.6, click(.5)); add(0.62, tone(1900, .06, 60, .15)); ding(0.75, 1180)
    else:
        add(0.12, swish(.25, .06)); ding(0.75, 1180); ding(1.2, 1570)
    return out

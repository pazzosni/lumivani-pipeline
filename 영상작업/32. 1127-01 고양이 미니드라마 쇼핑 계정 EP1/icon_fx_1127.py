# -*- coding: utf-8 -*-
# 아이콘 연출 (1127-01 고양이 미니 드라마 EP.1) — 전체 화면(1080x1920)용, 장면마다 다른 방식(이전 편 연출 재사용 없음)
#  notif : 흐림 없음. 위에서 휴대전화 알림 카드가 툭 떨어짐 "New sign-in attempt" → 둘째 줄 "Code needed ✕ — sign-in stopped" → "BLOCKED"
#  meter : 배경 중간 흐림. 가게 3곳(빨강·파랑·초록) 비밀번호 강도 막대가 차례로 차오르며 빨강→노랑→초록 + "STRONG" → "ALL NEW"
#  swipe : 배경 약하게 흐림. 할인 문자 카드가 왼쪽으로 밀리며 빨간 휴지통 칸이 드러남 → 카드가 날아가 사라짐 → "DELETED"
#  효과음도 종류마다 다름(모두 직접 합성). 길이는 모두 DUR초. 카드는 화면 위쪽(y 380~1000)에 — 가운데 큰 자막(y≈1300)과 겹치지 않게
# 쓰는 법: frame = popup(frame, kind, t - T0) ; 오디오에 sfx(sr, kind)를 T0에
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
FONT_B = os.path.join(HERE, "..", "fonts", "Inter-Bold.otf")
DUR, OUT0 = 2.4, 2.15
FACE, RED, GREEN, BLUE, YEL, INK, GREY = (245, 247, 250), (232, 60, 52), (46, 170, 90), (52, 110, 220), (245, 190, 30), (20, 24, 28), (150, 158, 168)
SS = 2
_cache = {}
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def _pop(u): u = max(0.0, min(1.0, u)); return 1 - math.exp(-7 * u) * math.cos(11 * u)
def _f(s, p=FONT): return ImageFont.truetype(p, int(s))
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
def _pill_at(out, text, size, fill, cx, cy, u, al=1.0):
    p = _scale(_pill(text, size, fill), 0.6 + 0.4 * _pop(u / 0.35))
    _paste(out, _alpha(p, min(1.0, u / 0.1) * al), cx - p.width / 2, cy - p.height / 2)
def _shadow(out, x, y, w, h, r=30, a=130):
    sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 30, w + 30, h + 30), radius=r, fill=(0, 0, 0, a)); _paste(out, sh.filter(ImageFilter.GaussianBlur(14)), x - 22, y - 16)
def _check(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
    d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.35), (cx + r * 0.5, cy - r * 0.35)], fill=(255, 255, 255, 255), width=max(3, int(r * 0.25)), joint="curve")
def _xmark(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,)); k = r * 0.42; w = max(3, int(r * 0.24))
    d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=(255, 255, 255, 255), width=w); d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=(255, 255, 255, 255), width=w)
def _blur(fr, b):
    return (fr.convert("RGB").filter(ImageFilter.GaussianBlur(b)) if b > 0.3 else fr.convert("RGB")).convert("RGBA")
def _shield(d, cx, cy, r, col):
    pts = [(cx - r, cy - r * 0.8), (cx, cy - r * 1.05), (cx + r, cy - r * 0.8), (cx + r * 0.85, cy + r * 0.3), (cx, cy + r * 1.05), (cx - r * 0.85, cy + r * 0.3)]
    d.polygon(pts, fill=col + (255,))

# ------------------------------------------------------------ 1) 알림 카드
T_LINE2 = 0.75; T_BLOCK = 1.2
def _notif(w, t):
    W_ = w * SS; Hh = int(W_ * 0.36); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W_ - 1, Hh - 1), radius=int(Hh * 0.22), fill=(250, 250, 252, 245), outline=(210, 214, 220, 255), width=SS * 2)
    ic = Hh * 0.26; icx, icy = Hh * 0.36, Hh * 0.36
    d.rounded_rectangle((icx - ic, icy - ic, icx + ic, icy + ic), radius=int(ic * 0.45), fill=(30, 140, 130, 255))
    _shield(d, icx, icy, ic * 0.6, (255, 255, 255))
    tx = icx + ic + W_ * 0.04
    d.text((tx, Hh * 0.13), "SECURITY", font=_f(Hh * 0.10, FONT_B), fill=GREY + (255,))
    d.text((tx, Hh * 0.27), "New sign-in attempt", font=_f(Hh * 0.15), fill=INK + (255,))
    if t >= T_LINE2:
        u = ease((t - T_LINE2) / 0.2); col = tuple(int(c * u + 250 * (1 - u)) for c in RED)
        d.text((tx, Hh * 0.55), "No code, no sign-in", font=_f(Hh * 0.12, FONT_B), fill=col + (255,))
        _xmark(d, W_ - Hh * 0.3, Hh * 0.68, Hh * 0.12 * min(1.0, _pop((t - T_LINE2) / 0.3) * 1.1), RED)
    return im.resize((w, Hh // SS), Image.LANCZOS)

# ------------------------------------------------------------ 2) 비밀번호 강도 막대
T_BAR = (0.35, 0.65, 0.95); FILL = 0.5; T_ALL = 1.6
STORE = (RED, BLUE, GREEN)
def _lerp(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
def _meters(w, t):
    W_ = w * SS; rh = int(W_ * 0.15); gap = int(rh * 0.35); Hh = 3 * rh + 2 * gap + 2 * SS * 6
    im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ow = SS * 3
    fs = _f(rh * 0.30)
    for i in range(3):
        y0 = SS * 6 + i * (rh + gap)
        d.rounded_rectangle((0, y0, W_ - 1, y0 + rh), radius=rh // 3, fill=(24, 28, 34, 235), outline=(255, 255, 255, 70), width=ow)
        d.rounded_rectangle((rh * 0.2, y0 + rh * 0.2, rh * 0.8, y0 + rh * 0.8), radius=rh // 8, fill=STORE[i] + (255,))   # 가게 색
        bx0, bx1 = rh * 1.05, W_ - rh * 2.3; by0, by1 = y0 + rh * 0.38, y0 + rh * 0.62
        d.rounded_rectangle((bx0, by0, bx1, by1), radius=int(rh * 0.12), fill=(70, 76, 86, 255))
        k = ease((t - T_BAR[i]) / FILL)
        if k > 0:
            col = _lerp(RED, YEL, min(1, k * 2)) if k < 0.5 else _lerp(YEL, GREEN, (k - 0.5) * 2)
            d.rounded_rectangle((bx0, by0, bx0 + (bx1 - bx0) * max(0.04, k), by1), radius=int(rh * 0.12), fill=col + (255,))
        lab = "WEAK" if k < 0.45 else ("OK" if k < 0.95 else "STRONG")
        lc = RED if k < 0.45 else (YEL if k < 0.95 else GREEN)
        d.text((W_ - rh * 2.1, y0 + rh * 0.32), lab, font=fs, fill=lc + (255,))
    return im.resize((w, Hh // SS), Image.LANCZOS)

# ------------------------------------------------------------ 3) 밀어서 지우기
T_SLIDE = 0.55; T_FLY = 1.05; T_DEL = 1.3
def _msg(w):
    k = ("msg", w)
    if k in _cache: return _cache[k]
    W_ = w * SS; Hh = int(W_ * 0.34); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W_ - 1, Hh - 1), radius=int(Hh * 0.18), fill=(250, 250, 252, 255), outline=(200, 204, 212, 255), width=SS * 2)
    r = Hh * 0.2; d.ellipse((Hh * 0.18, Hh * 0.18, Hh * 0.18 + 2 * r, Hh * 0.18 + 2 * r), fill=(46, 190, 100, 255))
    _ctext(d, Hh * 0.18 + r, Hh * 0.18 + r, "SMS", _f(r * 0.55), (255, 255, 255, 255))
    tx = Hh * 0.18 + 2 * r + W_ * 0.04
    d.text((tx, Hh * 0.16), "90% OFF! Today only", font=_f(Hh * 0.16), fill=RED + (255,))
    fl = _f(Hh * 0.13, FONT_B); t_ = "Tap the link to claim >"; d.text((tx, Hh * 0.50), t_, font=fl, fill=BLUE + (255,))
    d.line([(tx, Hh * 0.68), (tx + fl.getlength(t_), Hh * 0.68)], fill=BLUE + (255,), width=SS * 3)
    out = im.resize((w, Hh // SS), Image.LANCZOS); _cache[k] = out; return out
def _bin(w, h):
    W_, Hh = w * SS, h * SS; im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W_ - 1, Hh - 1), radius=int(Hh * 0.18), fill=RED + (255,))
    cx, cy, s = W_ - Hh * 0.55, Hh * 0.5, Hh * 0.22
    d.rectangle((cx - s, cy - s * 0.7, cx + s, cy - s * 0.5), fill=(255, 255, 255, 255))
    d.rectangle((cx - s * 0.35, cy - s * 0.95, cx + s * 0.35, cy - s * 0.7), fill=(255, 255, 255, 255))
    d.polygon([(cx - s * 0.8, cy - s * 0.4), (cx + s * 0.8, cy - s * 0.4), (cx + s * 0.6, cy + s * 1.1), (cx - s * 0.6, cy + s * 1.1)], fill=(255, 255, 255, 255))
    return im.resize((w, h), Image.LANCZOS)

# ------------------------------------------------------------ 화면에 얹기
def popup(fr, kind, t):
    """fr: 전체 화면 그림. t: 연출 시작 뒤 지난 시간(초). 범위 밖이면 그대로 돌려줌"""
    if t < 0 or t >= DUR: return fr
    mode = fr.mode; W, H = fr.size
    o = ease((t - OUT0) / (DUR - OUT0)) if t >= OUT0 else 0.0
    if kind == "notif":
        out = fr.convert("RGBA"); card = _notif(int(W * 0.86), t); u = _pop(t / 0.4)
        x = (W - card.width) / 2; y = 430 - (card.height + 450) * (1 - u) - (card.height + 450) * o
        _shadow(out, int(x), int(y), card.width, card.height, a=110); _paste(out, card, x, y)
        if t >= T_BLOCK: _pill_at(out, "BLOCKED", 70, RED, W / 2, y + card.height + 90, t - T_BLOCK, 1 - o)
        return out.convert(mode)
    if kind == "meter":
        out = _blur(fr, 14 * ease(t / 0.22) * (1 - o)); card = _meters(int(W * 0.84), t); u = _pop(t / 0.4)
        x = (W - card.width) / 2 - (1 - u) * 120; y = 440
        _paste(out, _alpha(card, min(1.0, t / 0.12) * (1 - o)), x, y)
        if t >= T_ALL: _pill_at(out, "ALL NEW", 70, GREEN, W / 2, y + card.height + 80, t - T_ALL, 1 - o)
        return out.convert(mode)
    # swipe
    out = _blur(fr, 8 * ease(t / 0.22) * (1 - o)); m = _msg(int(W * 0.86)); u = _pop(t / 0.35)
    x0 = (W - m.width) / 2; y = 560 + (1 - u) * 80
    if t >= T_SLIDE and t < T_FLY + 0.4:
        b = _bin(m.width, m.height); _paste(out, _alpha(b, min(1.0, (t - T_SLIDE) / 0.1) * (1 - ease((t - T_FLY - 0.2) / 0.2))), x0, y)
    dx = -0.30 * m.width * ease((t - T_SLIDE) / 0.3) - 1.6 * W * ease((t - T_FLY) / 0.3) ** 2
    if t < T_FLY + 0.35:
        _shadow(out, int(x0 + dx), int(y), m.width, m.height, a=90); _paste(out, _alpha(m, min(1.0, t / 0.1)), x0 + dx, y)
    if t >= T_DEL: _pill_at(out, "DELETED", 70, RED, W / 2, y + m.height / 2, t - T_DEL, 1 - o)
    return out.convert(mode)

def sfx(sr, kind="notif"):
    """연출 한 번의 효과음(길이 DUR, float32). 종류마다 다른 소리"""
    x = np.zeros(int(sr * DUR), np.float32); rng = np.random.default_rng(27)
    def add(t0, s):
        k = int(sr * t0); s = s[:len(x) - k]; x[k:k + len(s)] += s.astype(np.float32)
    def tone(f, dur, dec, amp=0.22): t = np.arange(int(sr * dur)) / sr; return np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * amp
    def swish(dur, amp=0.08): t = np.arange(int(sr * dur)) / sr; return rng.standard_normal(len(t)) * np.sin(np.pi * t / dur) ** 2 * amp
    if kind == "notif":
        add(0.0, tone(1568, 0.12, 18, 0.16)); add(0.1, tone(2093, 0.18, 14, 0.14))           # 알림 '띠링'
        add(T_LINE2, tone(330, 0.15, 14, 0.14)); add(T_LINE2 + 0.14, tone(262, 0.2, 10, 0.14))   # '뚜-둥' 거절음
        add(T_BLOCK, tone(150, 0.25, 9, 0.3)); add(T_BLOCK, swish(0.12, 0.12))                    # 도장 쿵
    elif kind == "meter":
        add(0.0, swish(0.3, 0.08))
        for i, tb in enumerate(T_BAR):                                                            # 차오르는 소리(음이 올라감)
            t = np.arange(int(sr * FILL)) / sr; f = 400 + 500 * t / FILL + 120 * i
            add(tb, np.sin(2 * np.pi * np.cumsum(f) / sr) * 0.08 * np.minimum(1, t / 0.05))
            add(tb + FILL, tone(990 + 160 * i, 0.12, 20, 0.15))
        add(T_ALL, tone(1318, 0.35, 8, 0.15)); add(T_ALL, tone(1760, 0.35, 9, 0.08))
    else:
        add(0.0, tone(1046, 0.1, 25, 0.12)); add(T_SLIDE, swish(0.25, 0.10))                    # 밀기
        add(T_FLY, swish(0.3, 0.16)); add(T_DEL, tone(523, 0.12, 16, 0.18)); add(T_DEL + 0.1, tone(392, 0.25, 9, 0.18))   # 휙 + 삭제음
    return x

KINDS = ("notif", "meter", "swipe")
if __name__ == "__main__":      # 확인용: 연출 3종을 시간별로 한 장에
    bg = Image.new("RGB", (1080, 1920), (150, 132, 112)); ImageDraw.Draw(bg).rectangle((0, 1100, 1080, 1920), fill=(120, 96, 70))
    ts = [0.15, 0.5, 0.8, 1.0, 1.3, 1.7, 2.0, 2.3]; sheet = Image.new("RGB", (240 * len(ts), 427 * 3))
    for r, k in enumerate(KINDS):
        for c, t in enumerate(ts): sheet.paste(popup(bg, k, t).resize((240, 427)), (c * 240, r * 427))
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    sheet.save(os.path.join(HERE, "preview", "_icons_check.jpg"), quality=88); print("ok", [float(np.abs(sfx(24000, k)).max()) for k in KINDS])

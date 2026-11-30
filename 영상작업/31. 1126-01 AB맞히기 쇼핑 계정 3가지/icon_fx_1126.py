# -*- coding: utf-8 -*-
# 아이콘 연출 (1126-01 A/B 맞히기: 쇼핑 계정 3가지) — 라운드마다 서로 다른 방식(이전 편 연출 재사용 없음)
#  slots : 배경 중간 흐림. 비밀번호 칸 3줄이 모두 같은 글자(빨강 "SAME") → 슬롯머신처럼 위로 굴러 서로 다른 글자로 멈춤 → 초록 체크 + "ALL DIFFERENT"
#  gate  : 배경 흐림 없음, 오른쪽에서 카드가 밀려 들어옴. 자물쇠 2개 — 1번(PASSWORD)은 고리가 '딸깍' 열림,
#          2번(CODE)은 덜컹덜컹 흔들려도 안 열림 → "STILL LOCKED"
#  tear  : 배경 약하게 흐림, 가운데 문자 말풍선("90% OFF! Tap the link") → 지그재그로 찢어져 두 조각이 떨어짐 → "SKIP THE LINK"
#  효과음도 종류마다 다름(모두 직접 합성). 길이는 모두 DUR초.
# 쓰는 법: frame = popup(area_img, kind, t - T0) ; track += sfx(sr, kind) at T0
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
FONT_B = os.path.join(HERE, "..", "fonts", "Inter-Bold.otf")
DUR, OUT0 = 2.4, 2.15
FACE, RED, GREEN, BLUE, GOLD, INK, GREY = (245, 247, 250), (232, 60, 52), (46, 170, 90), (52, 110, 220), (240, 190, 40), (20, 24, 28), (150, 158, 168)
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
def _blur(area, b):
    return (area.convert("RGB").filter(ImageFilter.GaussianBlur(b)) if b > 0.3 else area.convert("RGB")).convert("RGBA")

# ------------------------------------------------------------ 1) 슬롯머신 비밀번호
T_SAME = 0.25; T_SPIN = 0.8; T_STOP = (1.25, 1.45, 1.65); T_ALL = 1.8
SAME = "fluffy123"
NEWPW = ("Rx7#tQ9m", "b2!Lk8wZ", "Hn4$vP1e")     # 지어낸 예시 글자(실제 비밀번호 아님)
REEL = ("k9@Wq2", "Zt5&mY", "p3!Dd7", "Gv8#Lx", "s1$Nf6", "Qe4%Rb")
STORE = (RED, BLUE, GREEN)
def _slots(w, t):
    W_ = w * SS; rh = int(W_ * 0.17); gap = int(rh * 0.28); Hh = 3 * rh + 2 * gap + int(rh * 0.5)
    im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ow = max(4, W_ // 110)
    fm = _f(rh * 0.46, FONT_B)
    for i in range(3):
        y0 = int(rh * 0.25) + i * (rh + gap); stop = t >= T_STOP[i]; spin = T_SPIN <= t < T_STOP[i]
        d.rounded_rectangle((ow, y0, W_ - ow, y0 + rh), radius=rh // 3, fill=FACE + (255,),
                            outline=(GREEN if stop else (RED if t >= T_SAME else INK)) + (255,), width=ow * (2 if t >= T_SAME else 1))
        d.rounded_rectangle((ow * 3, y0 + ow * 2, ow * 3 + rh * 0.62, y0 + rh - ow * 2), radius=rh // 5, fill=STORE[i] + (255,))   # 가게 색 칸
        tx = ow * 3 + rh * 0.62 + W_ * 0.05; tw = W_ - tx - rh * 1.1
        # 글자 칸(위로 굴러감) — 칸 안에서만 보이게 따로 그려 붙임
        cell = Image.new("RGBA", (int(tw), rh - 4 * ow), (0, 0, 0, 0)); cd = ImageDraw.Draw(cell); ch = cell.height
        if spin:
            off = ((t - T_SPIN) * 9.0 + i * 0.37) % len(REEL)
            for k in range(-1, 2):
                idx = int(off) + k; yy = ch / 2 - (off - int(off)) * ch + k * ch
                _ctext(cd, cell.width / 2, yy, REEL[idx % len(REEL)], fm, (90, 96, 106, 255))
        elif stop:
            u = _pop((t - T_STOP[i]) / 0.3); yy = ch / 2 - (1 - u) * ch * 0.35
            _ctext(cd, cell.width / 2, yy, NEWPW[i], fm, INK + (255,))
        else:
            _ctext(cd, cell.width / 2, ch / 2, SAME, fm, (RED if t >= T_SAME else INK) + (255,))
        im.alpha_composite(cell, (int(tx), y0 + 2 * ow))
        mx = W_ - rh * 0.6
        if stop: _check(d, mx, y0 + rh / 2, rh * 0.3 * min(1.0, _pop((t - T_STOP[i]) / 0.3) * 1.1), GREEN)
        elif t >= T_SAME and not spin: _xmark(d, mx, y0 + rh / 2, rh * 0.3 * min(1.0, _pop((t - T_SAME - i * 0.06) / 0.3) * 1.1), RED)
    return im.resize((w, Hh // SS), Image.LANCZOS)

# ------------------------------------------------------------ 2) 자물쇠 두 개
T_OPEN = 0.6; T_RATTLE = (1.0, 1.55); T_STILL = 1.6
def _padlock(s, col, open_k, label):
    W_ = s * SS; Hh = int(W_ * 1.45); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ow = max(5, W_ // 22)
    bx0, by0, bx1, by1 = W_ * 0.08, Hh * 0.42, W_ * 0.92, Hh * 0.92
    lift = open_k * Hh * 0.13
    r_ = W_ * 0.28; cx = W_ / 2; top = Hh * 0.16 - lift
    d.arc((cx - r_, top, cx + r_, top + 2 * r_), 180, 360, fill=GREY + (255,), width=int(W_ * 0.1))
    d.line([(cx - r_ + W_ * 0.05, top + r_), (cx - r_ + W_ * 0.05, by0 + W_ * 0.04 - lift * (0 if open_k < 0.5 else 1))], fill=GREY + (255,), width=int(W_ * 0.1))
    d.line([(cx + r_ - W_ * 0.05, top + r_), (cx + r_ - W_ * 0.05, by0 + W_ * 0.04 - (lift * 1.8 if open_k > 0 else 0))], fill=GREY + (255,), width=int(W_ * 0.1))
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=int(W_ * 0.1), fill=col + (255,), outline=INK + (255,), width=ow)
    d.ellipse((cx - W_ * 0.07, by0 + (by1 - by0) * 0.32, cx + W_ * 0.07, by0 + (by1 - by0) * 0.32 + W_ * 0.14), fill=INK + (255,))
    d.rectangle((cx - W_ * 0.03, by0 + (by1 - by0) * 0.42, cx + W_ * 0.03, by0 + (by1 - by0) * 0.68), fill=INK + (255,))
    return im.resize((s, Hh // SS), Image.LANCZOS)
def _gate_card(w, t):
    W_ = w * SS; Hh = int(W_ * 0.78); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W_ - 1, Hh - 1), radius=int(W_ * 0.06), fill=(24, 28, 34, 235), outline=(255, 255, 255, 60), width=SS * 2)
    small = im.resize((w, Hh // SS), Image.LANCZOS); s = int(w * 0.27)
    ok = ease((t - T_OPEN) / 0.18)
    l1 = _padlock(s, GREEN if ok > 0.5 else (120, 128, 138), ok, "")
    sh = 0
    if T_RATTLE[0] <= t < T_RATTLE[1]: sh = 10 * math.sin((t - T_RATTLE[0]) * 70) * (1 - (t - T_RATTLE[0]) / (T_RATTLE[1] - T_RATTLE[0]) * 0.5)
    l2 = _padlock(s, RED if t >= T_RATTLE[0] else (120, 128, 138), 0.0, "")
    y = int(small.height * 0.12)
    _paste(small, l1, w * 0.27 - s / 2, y); _paste(small, l2, w * 0.73 - s / 2 + sh, y)
    dd = ImageDraw.Draw(small); fb = _f(w * 0.058)
    _ctext(dd, w * 0.27, small.height * 0.86, "1  PASSWORD", fb, (255, 255, 255, 255))
    _ctext(dd, w * 0.73, small.height * 0.86, "2  CODE", fb, (255, 255, 255, 255))
    if ok > 0.5: _check(dd, w * 0.27 + s * 0.42, y + s * 0.62, w * 0.035, GREEN)
    return small

# ------------------------------------------------------------ 3) 찢어지는 문자 말풍선
T_TEAR = 0.85; T_SKIP = 1.25
def _bubble(w):
    k = ("bubble", w)
    if k in _cache: return _cache[k]
    W_ = w * SS; Hh = int(W_ * 0.46); im = Image.new("RGBA", (W_, Hh + int(W_ * 0.06)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W_ - 1, Hh), radius=int(W_ * 0.08), fill=(235, 236, 240, 255), outline=INK + (255,), width=SS * 3)
    d.polygon([(W_ * 0.12, Hh - 2), (W_ * 0.22, Hh - 2), (W_ * 0.08, Hh + W_ * 0.06)], fill=(235, 236, 240, 255))
    _ctext(d, W_ / 2, Hh * 0.30, "90% OFF TODAY!", _f(Hh * 0.20), RED + (255,))
    fl = _f(Hh * 0.15, FONT_B); t_ = "Tap the link  >"; tw = fl.getlength(t_)
    d.text((W_ / 2 - tw / 2, Hh * 0.55), t_, font=fl, fill=BLUE + (255,))
    d.line([(W_ / 2 - tw / 2, Hh * 0.75), (W_ / 2 + tw / 2, Hh * 0.75)], fill=BLUE + (255,), width=SS * 3)
    out = im.resize((w, im.height // SS), Image.LANCZOS); _cache[k] = out; return out
def _halves(b):
    k = ("halves", b.size)
    if k in _cache: return _cache[k]
    w, h = b.size; n = 9; pts = [(w * 0.5 + (w * 0.05 if i % 2 else -w * 0.05), h * i / (n - 1)) for i in range(n)]
    ml = Image.new("L", b.size, 0); ImageDraw.Draw(ml).polygon([(0, 0)] + pts + [(0, h)], fill=255)
    mr = Image.new("L", b.size, 0); ImageDraw.Draw(mr).polygon([(w, 0)] + pts + [(w, h)], fill=255)
    L_ = b.copy(); L_.putalpha(Image.fromarray(np.minimum(np.asarray(b.split()[3]), np.asarray(ml)))); R_ = b.copy(); R_.putalpha(Image.fromarray(np.minimum(np.asarray(b.split()[3]), np.asarray(mr))))
    _cache[k] = (L_, R_); return L_, R_

# ------------------------------------------------------------ 화면에 얹기
def popup(area, kind, t):
    """area: PIL 그림(그림 영역). t: 연출 시작 뒤 지난 시간(초). 범위 밖이면 그대로 돌려줌"""
    if t < 0 or t >= DUR: return area
    mode = area.mode; W, H = area.size
    o = ease((t - OUT0) / (DUR - OUT0)) if t >= OUT0 else 0.0
    if kind == "slots":                                                 # 가운데, 배경 중간 흐림, 아래로 살짝 떨어지며 나타남
        out = _blur(area, 14 * ease(t / 0.22) * (1 - o))
        card = _slots(int(W * 0.80), t); u = _pop(t / 0.4)
        x = (W - card.width) / 2; y = H / 2 - card.height / 2 - 90 - (1 - u) * 60
        _shadow(out, int(x), int(y), card.width, card.height, a=90); _paste(out, _alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
        if T_SAME + 0.15 <= t < T_SPIN: _pill_at(out, "SAME", 58, RED, W / 2, y + card.height + 60, t - T_SAME - 0.15, 1 - ease((t - T_SPIN + 0.1) / 0.1))
        if t >= T_ALL: _pill_at(out, "ALL DIFFERENT", 58, GREEN, W / 2, y + card.height + 60, t - T_ALL, 1 - o)
        return out.convert(mode)
    if kind == "gate":                                                  # 흐림 없음, 오른쪽에서 밀려 들어옴
        out = area.convert("RGBA"); card = _gate_card(int(W * 0.78), t)
        u = _pop(t / 0.45); x = (W - card.width) / 2 + (1 - u) * (W * 0.9) + o * W; y = H / 2 - card.height / 2 - 110
        _shadow(out, int(x), int(y), card.width, card.height, a=110); _paste(out, card, x, y)
        if t >= T_STILL: _pill_at(out, "STILL LOCKED", 58, RED, W / 2, y + card.height + 62, t - T_STILL, 1 - o)
        return out.convert(mode)
    # tear: 말풍선이 찢어져 떨어짐, 배경 약하게 흐림
    out = _blur(area, 8 * ease(t / 0.22) * (1 - o))
    b = _bubble(int(W * 0.74)); cx, cy = W / 2, H / 2 - 150
    if t < T_TEAR:
        s = 0.3 + 0.7 * _pop(t / 0.35); sh = 0
        if t > T_TEAR - 0.25: sh = 6 * math.sin(t * 95)
        bb = _scale(b, s); _paste(out, _alpha(bb, min(1.0, t / 0.08)), cx - bb.width / 2 + sh, cy - bb.height / 2)
    else:
        u = t - T_TEAR; L_, R_ = _halves(b); al = 1 - ease((u - 0.7) / 0.35)
        for half, dx, rot in ((L_, -1, 14), (R_, 1, -16)):
            big = Image.new("RGBA", (b.width * 2, b.height * 3), (0, 0, 0, 0)); big.alpha_composite(half, (b.width // 2, b.height))
            r = big.rotate(rot * ease(u / 0.6), resample=Image.BICUBIC, center=(big.width / 2, big.height / 2))
            _paste(out, _alpha(r, al), cx - big.width / 2 + dx * 140 * ease(u / 0.5), cy - big.height / 2 + 900 * u * u)
        if u < 0.1:
            fl = Image.new("RGBA", out.size, (255, 255, 255, int(110 * (1 - u / 0.1)))); out.alpha_composite(fl)
    if t >= T_SKIP: _pill_at(out, "SKIP THE LINK", 62, GREEN, W / 2, cy + 40, t - T_SKIP, 1 - o)
    return out.convert(mode)

def sfx(sr, kind="slots"):
    """연출 한 번의 효과음(길이 DUR, float32). 종류마다 다른 소리"""
    x = np.zeros(int(sr * DUR), np.float32); rng = np.random.default_rng(26)
    def add(t0, s):
        k = int(sr * t0); s = s[:len(x) - k]; x[k:k + len(s)] += s.astype(np.float32)
    def tone(f, dur, dec, amp=0.22): t = np.arange(int(sr * dur)) / sr; return np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * amp
    def swish(dur, amp=0.08): t = np.arange(int(sr * dur)) / sr; return rng.standard_normal(len(t)) * np.sin(np.pi * t / dur) ** 2 * amp
    def click(amp=0.3, dec=260): t = np.arange(int(sr * 0.03)) / sr; return rng.standard_normal(len(t)) * np.exp(-t * dec) * amp
    if kind == "slots":
        add(0.0, swish(0.3, 0.08)); add(T_SAME, tone(220, 0.25, 9, 0.14))                    # '삐-' 같음
        k = T_SPIN
        while k < T_STOP[2]: add(k, click(0.12, 400)); k += 0.055                               # 릴 굴러가는 소리
        for i, ts in enumerate(T_STOP): add(ts, tone(880 + 220 * i, 0.12, 20, 0.16))           # 멈출 때마다 음이 올라감
        add(T_ALL, tone(1318, 0.35, 8, 0.15)); add(T_ALL, tone(1760, 0.35, 9, 0.08))
    elif kind == "gate":
        add(0.0, swish(0.4, 0.10)); add(T_OPEN, click(0.35, 180)); add(T_OPEN + 0.02, tone(1500, 0.08, 50, 0.14))   # 딸깍
        for k in range(6): add(T_RATTLE[0] + k * 0.09, click(0.28, 120)); add(T_RATTLE[0] + k * 0.09, tone(310, 0.06, 40, 0.10))  # 덜컹
        add(T_STILL, tone(196, 0.3, 7, 0.16))
    else:
        add(0.0, tone(1046, 0.1, 25, 0.14)); add(0.08, tone(1318, 0.12, 22, 0.12))           # 문자 알림 '띠링'
        t = np.arange(int(sr * 0.32)) / sr; rip = rng.standard_normal(len(t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * t))) * np.exp(-t * 6) * 0.16
        add(T_TEAR, rip)                                                                        # 찌익
        add(T_SKIP, tone(784, 0.15, 12, 0.16)); add(T_SKIP + 0.1, tone(1046, 0.25, 9, 0.16))
    return x

KINDS = ("slots", "gate", "tear")
if __name__ == "__main__":      # 확인용: 연출 3종을 시간별로 한 장에
    bg = Image.new("RGB", (1080, 1090), (150, 132, 112)); ImageDraw.Draw(bg).rectangle((0, 640, 1080, 1090), fill=(120, 96, 70))
    ts = [0.15, 0.5, 0.9, 1.1, 1.35, 1.6, 1.9, 2.3]; sheet = Image.new("RGB", (360 * len(ts), 363 * 3))
    for r, k in enumerate(KINDS):
        for c, t in enumerate(ts): sheet.paste(popup(bg, k, t).resize((360, 363)), (c * 360, r * 363))
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    sheet.save(os.path.join(HERE, "preview", "_icons_check.jpg"), quality=88); print("ok", [float(np.abs(sfx(24000, k)).max()) for k in KINDS])

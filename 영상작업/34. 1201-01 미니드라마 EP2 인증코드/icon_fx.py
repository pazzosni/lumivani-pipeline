# -*- coding: utf-8 -*-
# 아이콘 연출 (1201-01 미니 드라마 EP.2) — 전체 화면용, 이전 편(1112~1127) 연출 재사용 없음
#  codes   : 배경 중간 흐림. 코드 칸 6개(●)가 오른쪽 검은 연기 덩어리 쪽으로 끌려가다가, 위에서 자물쇠가 '쿵' 내려앉아 막음 → 칸이 초록 → "KEEP IT TO YOURSELF"
#  nolink  : 흐림 없음. 문자 카드의 전화 아이콘·밑줄 링크에 빨간 사선이 그어짐 → 옆에 쇼핑백 앱 아이콘이 튀어나오며 초록 물결 → "OPEN THE APP"
#  signout : 배경 약하게 흐림. 휴대전화·노트북·태블릿 아이콘 3개가 차례로 문 화살표와 함께 회색으로 꺼짐 → "SIGNED OUT"
#  카드는 화면 위쪽(y 380~1150) — 자막 칸(1215~)과 겹치지 않게. 효과음은 모두 매끈한 소리(페이드, 이어 붙이지 않음)
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
FONT_B = os.path.join(HERE, "..", "fonts", "Inter-Bold.otf")
DUR, OUT0 = 2.4, 2.15
FACE, RED, GREEN, BLUE, YEL, INK, GREY, TEALC = (245, 247, 250), (232, 60, 52), (46, 170, 90), (52, 110, 220), (245, 190, 30), (20, 24, 28), (150, 158, 168), (40, 160, 150)
SS = 2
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
def _blur(fr, b):
    return (fr.convert("RGB").filter(ImageFilter.GaussianBlur(b)) if b > 0.3 else fr.convert("RGB")).convert("RGBA")
def _lerp(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

# ------------------------------------------------------------ 1) 코드 칸 + 자물쇠
T_PULL, T_LOCK, T_OK = 0.35, 1.0, 1.35
def _smoke(d, cx, cy, r, t):
    for k in range(7):
        a = k * 0.9 + t * 3; rr = r * (0.55 + 0.25 * math.sin(a * 1.7))
        x = cx + r * 0.45 * math.cos(a); y = cy + r * 0.35 * math.sin(a * 1.3)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(20, 20, 24, 150))
def _codes(w, t):
    W_ = w * SS; Hh = int(W_ * 0.62); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if t < T_LOCK + 0.2: _smoke(d, W_ * 0.86, Hh * 0.62, W_ * 0.12 * (1 - ease((t - T_LOCK) / 0.2)), t)
    bw, gap = W_ * 0.105, W_ * 0.02; x0 = W_ * 0.06; y0 = Hh * 0.52
    pull = ease((t - T_PULL) / 0.6) * (1 - ease((t - T_LOCK) / 0.15))
    ok = t >= T_OK
    for i in range(6):
        dx = pull * (W_ * 0.06) * (i + 1) / 6
        x = x0 + i * (bw + gap) + dx; col = GREEN if ok else (RED if pull > 0.3 else BLUE)
        d.rounded_rectangle((x, y0, x + bw, y0 + bw * 1.25), radius=int(bw * 0.2), fill=(255, 255, 255, 255), outline=col + (255,), width=SS * 4)
        d.ellipse((x + bw * 0.32, y0 + bw * 0.45, x + bw * 0.68, y0 + bw * 0.81), fill=INK + (255,))
    # 자물쇠(위에서 내려옴)
    if t >= T_LOCK - 0.25:
        k = _pop((t - (T_LOCK - 0.25)) / 0.3); cx = x0 + 3 * (bw + gap) - gap / 2; s = W_ * 0.13
        ly = -s * 2 + (y0 - s * 1.15 + s * 2) * k
        d.arc((cx - s * 0.55, ly - s * 0.75, cx + s * 0.55, ly + s * 0.45), 180, 360, fill=GREY + (255,), width=int(s * 0.2))
        d.rounded_rectangle((cx - s * 0.8, ly - s * 0.1, cx + s * 0.8, ly + s * 0.95), radius=int(s * 0.18), fill=(GREEN if ok else YEL) + (255,), outline=INK + (255,), width=SS * 4)
        d.ellipse((cx - s * 0.13, ly + s * 0.25, cx + s * 0.13, ly + s * 0.51), fill=INK + (255,))
    return im.resize((w, Hh // SS), Image.LANCZOS)

# ------------------------------------------------------------ 2) 번호·링크 금지 → 앱 열기
T_X1, T_X2, T_APP, T_PILL2 = 0.45, 0.75, 1.1, 1.45
def _msgcard(w, t):
    W_ = w * SS; Hh = int(W_ * 0.42); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W_ * 0.64, Hh - 1), radius=int(Hh * 0.12), fill=(250, 250, 252, 255), outline=(200, 204, 212, 255), width=SS * 2)
    # 전화 아이콘 줄
    py = Hh * 0.30; d.rounded_rectangle((W_ * 0.05, py - Hh * 0.09, W_ * 0.13, py + Hh * 0.09), radius=int(Hh * 0.04), fill=(60, 180, 100, 255))
    d.rounded_rectangle((W_ * 0.16, py - Hh * 0.04, W_ * 0.56, py + Hh * 0.04), radius=int(Hh * 0.04), fill=(170, 176, 186, 255))
    # 링크 줄(파란 밑줄)
    ly = Hh * 0.68; d.rounded_rectangle((W_ * 0.05, ly - Hh * 0.04, W_ * 0.56, ly + Hh * 0.04), radius=int(Hh * 0.04), fill=(120, 160, 235, 255))
    d.line([(W_ * 0.05, ly + Hh * 0.08), (W_ * 0.56, ly + Hh * 0.08)], fill=BLUE + (255,), width=SS * 4)
    for (tx, yy) in ((T_X1, py), (T_X2, ly)):
        k = ease((t - tx) / 0.2)
        if k > 0: d.line([(W_ * 0.03, yy + Hh * 0.12), (W_ * 0.03 + (W_ * 0.56) * k, yy + Hh * 0.12 - Hh * 0.24 * k)], fill=RED + (255,), width=SS * 9)
    # 앱 아이콘
    if t >= T_APP:
        u = _pop((t - T_APP) / 0.35); s = Hh * 0.62 * (0.4 + 0.6 * u); cx, cy = W_ * 0.83, Hh * 0.5
        for j in range(3):                                          # 초록 물결
            rr = s * 0.6 + (t - T_APP) * W_ * 0.12 - j * W_ * 0.04
            if rr > s * 0.5: d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=GREEN + (max(0, int(160 - rr / W_ * 500)),), width=SS * 3)
        d.rounded_rectangle((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), radius=int(s * 0.22), fill=TEALC + (255,))
        b = s * 0.22; d.rectangle((cx - b, cy - b * 0.5, cx + b, cy + b * 1.1), fill=(255, 255, 255, 255))
        d.arc((cx - b * 0.6, cy - b * 1.2, cx + b * 0.6, cy + b * 0.1), 180, 360, fill=(255, 255, 255, 255), width=SS * 4)
    return im.resize((w, Hh // SS), Image.LANCZOS)

# ------------------------------------------------------------ 3) 모든 기기 로그아웃
T_DEV = (0.4, 0.7, 1.0); T_PILL3 = 1.35
def _device(d, kind, cx, cy, s, col):
    if kind == "phone": d.rounded_rectangle((cx - s * 0.32, cy - s * 0.55, cx + s * 0.32, cy + s * 0.55), radius=int(s * 0.1), outline=col + (255,), width=SS * 5)
    elif kind == "laptop":
        d.rounded_rectangle((cx - s * 0.55, cy - s * 0.45, cx + s * 0.55, cy + s * 0.25), radius=int(s * 0.06), outline=col + (255,), width=SS * 5)
        d.line([(cx - s * 0.75, cy + s * 0.38), (cx + s * 0.75, cy + s * 0.38)], fill=col + (255,), width=SS * 7)
    else: d.rounded_rectangle((cx - s * 0.48, cy - s * 0.52, cx + s * 0.48, cy + s * 0.52), radius=int(s * 0.1), outline=col + (255,), width=SS * 5)
def _devices(w, t):
    W_ = w * SS; Hh = int(W_ * 0.4); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W_ - 1, Hh - 1), radius=int(Hh * 0.14), fill=(24, 28, 34, 235), outline=(255, 255, 255, 60), width=SS * 2)
    s = Hh * 0.42
    for i, kind in enumerate(("phone", "laptop", "tablet")):
        cx = W_ * (0.2 + 0.3 * i); cy = Hh * 0.45; k = ease((t - T_DEV[i]) / 0.25)
        _device(d, kind, cx, cy, s, _lerp((240, 244, 248), (90, 96, 106), k))
        if k > 0:                                                   # 문 화살표가 오른쪽으로 빠져나감
            ax = cx + s * 0.45 + s * 0.35 * k; ay = Hh * 0.82
            d.line([(cx - s * 0.1, ay), (ax, ay)], fill=RED + (int(255 * k),), width=SS * 6)
            d.polygon([(ax, ay - s * 0.12), (ax + s * 0.18, ay), (ax, ay + s * 0.12)], fill=RED + (int(255 * k),))
    return im.resize((w, Hh // SS), Image.LANCZOS)

def popup(fr, kind, t):
    if t < 0 or t >= DUR: return fr
    mode = fr.mode; W, H = fr.size
    o = ease((t - OUT0) / (DUR - OUT0)) if t >= OUT0 else 0.0
    if kind == "codes":
        out = _blur(fr, 12 * ease(t / 0.22) * (1 - o)); card = _codes(int(W * 0.9), t); u = _pop(t / 0.35)
        x = (W - card.width) / 2; y = 470 - (1 - u) * 60
        _paste(out, _alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
        if t >= T_OK: _pill_at(out, "KEEP IT TO YOURSELF", 58, GREEN, W / 2, y + card.height + 40, t - T_OK, 1 - o)
        return out.convert(mode)
    if kind == "nolink":
        out = fr.convert("RGBA"); card = _msgcard(int(W * 0.9), t); u = _pop(t / 0.4)
        x = (W - card.width) / 2; y = 470 + (1 - u) * 120 + o * 80
        _shadow(out, int(x), int(y), int(card.width * 0.64), card.height, a=90); _paste(out, _alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
        if t >= T_PILL2: _pill_at(out, "OPEN THE APP", 62, GREEN, W / 2, y + card.height + 80, t - T_PILL2, 1 - o)
        return out.convert(mode)
    out = _blur(fr, 8 * ease(t / 0.22) * (1 - o)); card = _devices(int(W * 0.86), t); u = _pop(t / 0.4)
    x = (W - card.width) / 2; y = 500 - (1 - u) * 80
    _shadow(out, int(x), int(y), card.width, card.height, a=100); _paste(out, _alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
    if t >= T_PILL3: _pill_at(out, "SIGNED OUT", 64, RED, W / 2, y + card.height + 80, t - T_PILL3, 1 - o)
    return out.convert(mode)

# ------------------------------------------------------------ 효과음(매끈하게 — 음마다 페이드, 겹쳐 더함)
def sfx(sr, kind="codes"):
    x = np.zeros(int(sr * DUR), np.float32)
    def add(t0, s):
        k = int(sr * t0); s = s[:len(x) - k]; x[k:k + len(s)] += s.astype(np.float32)
    def win(n, a=0.3):
        w = np.ones(n, np.float32); k = max(1, int(n * a)); r = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))).astype(np.float32); w[:k] = r; w[-k:] = r[::-1]; return w
    def gl(f0, f1, d, amp):
        n = int(sr * d); t = np.arange(n) / sr; f = f0 + (f1 - f0) * t / d
        return np.sin(2 * np.pi * np.cumsum(f) / sr) * win(n) * amp
    def thud(amp):
        n = int(sr * 0.3); t = np.arange(n) / sr; s = np.sin(2 * np.pi * (120 - 60 * t / 0.3) * t) * np.exp(-t * 10); s[:int(sr * 0.01)] *= np.linspace(0, 1, int(sr * 0.01)); return s * amp
    if kind == "codes":
        add(0.0, gl(500, 700, 0.2, 0.08)); add(T_PULL, gl(400, 250, 0.6, 0.07))         # 끌려가는 '우웅'
        add(T_LOCK, thud(0.25)); add(T_OK, gl(880, 900, 0.3, 0.1)); add(T_OK + 0.1, gl(1318, 1330, 0.35, 0.07))
    elif kind == "nolink":
        add(0.0, gl(700, 900, 0.15, 0.08))
        for tx in (T_X1, T_X2): add(tx, gl(300, 180, 0.18, 0.1))                          # 사선 긋기 '슥'
        add(T_APP, gl(500, 1000, 0.25, 0.1)); add(T_PILL2, gl(1046, 1060, 0.3, 0.09))
    else:
        add(0.0, gl(600, 750, 0.15, 0.07))
        for i, td in enumerate(T_DEV): add(td, gl(700 - 120 * i, 300 - 40 * i, 0.22, 0.09))  # 꺼지는 '뚜웅' 3번(점점 낮게)
        add(T_PILL3, gl(392, 400, 0.35, 0.1))
    return x

KINDS = ("codes", "nolink", "signout")
if __name__ == "__main__":
    bg = Image.new("RGB", (1080, 1920), (150, 132, 112)); ImageDraw.Draw(bg).rectangle((0, 1100, 1080, 1920), fill=(120, 96, 70))
    ts = [0.15, 0.5, 0.8, 1.05, 1.3, 1.6, 2.0, 2.3]; sheet = Image.new("RGB", (240 * len(ts), 427 * 3))
    for r, k in enumerate(KINDS):
        for c, t in enumerate(ts): sheet.paste(popup(bg, k, t).resize((240, 427)), (c * 240, r * 427))
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    sheet.save(os.path.join(HERE, "preview", "_icons_check.jpg"), quality=88); print("ok", [round(float(np.abs(sfx(24000, k)).max()), 3) for k in KINDS])

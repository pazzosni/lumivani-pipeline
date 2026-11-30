# 아이콘 연출 (1125-01 루프: 쇼핑 계정 3가지) — STEP마다 서로 다른 방식(이전 편 연출 재사용 없음, 둥근 게이지 없음)
#  keys    : 가운데 + 배경 강하게 흐림. 열쇠 하나가 흔들리다 '팅' 하고 빨강·파랑·초록 열쇠 3개로 갈라져 부채꼴로 펼쳐짐 → "ONE KEY EACH"
#  code    : 배경 흐림 없음, 아래에서 카드가 올라옴. "PASSWORD ✓" 줄 → 칸 4개에 숫자가 하나씩 찍힘 → 카드 테두리 초록 + "CODE NEEDED"
#  address : 배경 약하게 흐림, 위에서 주소창이 내려옴. 가짜 할인 링크가 빨간 줄로 그어져 지워짐 → 한 글자씩 직접 입력 + 초록 자물쇠
#  효과음도 종류마다 다름(모두 직접 합성). 길이는 모두 DUR초.
# 쓰는 법: frame = popup(area_img, kind, t - T0) ; track += sfx(sr, kind) at T0
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
FONT_B = os.path.join(HERE, "..", "fonts", "Inter-Bold.otf")
DUR, OUT0 = 2.3, 2.05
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

# ------------------------------------------------------------ 1) 갈라지는 열쇠
T_SPLIT = 0.75; T_KTAG = 1.15
def _key(L, col):
    """옆으로 누운 열쇠(머리 왼쪽, 이 오른쪽). L = 길이(px)"""
    k = ("key", L, col)
    if k in _cache: return _cache[k]
    W = L * SS; Hh = int(W * 0.42); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ow = max(4, W // 60)
    r = Hh * 0.42; cx, cy = r + ow, Hh / 2
    d.rounded_rectangle((cx, cy - Hh * 0.09, W * 0.95, cy + Hh * 0.09), radius=int(Hh * 0.05), fill=col + (255,), outline=INK + (255,), width=ow)
    for x0 in (0.70, 0.82):                                             # 열쇠 이
        d.rectangle((W * x0, cy, W * (x0 + 0.07), cy + Hh * 0.30), fill=col + (255,), outline=INK + (255,), width=ow)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,), outline=INK + (255,), width=ow)
    d.ellipse((cx - r * 0.38, cy - r * 0.38, cx + r * 0.38, cy + r * 0.38), fill=(0, 0, 0, 0), outline=INK + (255,), width=ow)
    out = im.resize((L, int(L * 0.42)), Image.LANCZOS); _cache[k] = out; return out

# ------------------------------------------------------------ 2) 인증 코드 카드
T_PW = 0.35; T_DIG = (0.75, 0.93, 1.11, 1.29); T_OK = 1.5
DIGITS = "3815"
def _code_card(w, t):
    W = w * SS; Hh = int(W * 0.62); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ow = max(4, W // 90)
    ok = t >= T_OK
    d.rounded_rectangle((ow, ow, W - ow, Hh - ow), radius=int(W * 0.07), fill=FACE + (255,), outline=(GREEN if ok else INK) + (255,), width=ow * (3 if ok else 1))
    fb = _f(Hh * 0.11, FONT_B)
    d.text((W * 0.08, Hh * 0.10), "PASSWORD", font=fb, fill=GREY + (255,))
    d.text((W * 0.08 + fb.getlength("PASSWORD  "), Hh * 0.10), "••••••", font=fb, fill=INK + (255,))
    if t >= T_PW: _check(d, W * 0.86, Hh * 0.17, Hh * 0.08 * min(1.0, _pop((t - T_PW) / 0.3) * 1.1), GREEN)
    d.text((W * 0.08, Hh * 0.33), "CODE", font=fb, fill=GREY + (255,))
    bw, gap = W * 0.18, W * 0.035; x0 = (W - (4 * bw + 3 * gap)) / 2; y0 = Hh * 0.50
    fd = _f(Hh * 0.26)
    for i in range(4):
        x = x0 + i * (bw + gap); on = t >= T_DIG[i]
        d.rounded_rectangle((x, y0, x + bw, y0 + Hh * 0.36), radius=int(bw * 0.15), fill=(255, 255, 255, 255),
                            outline=((GREEN if ok else BLUE) if on else (200, 205, 212)) + (255,), width=ow)
        if on:
            u = min(1.0, (t - T_DIG[i]) / 0.12); f = _f(Hh * 0.26 * (0.6 + 0.4 * u))
            _ctext(d, x + bw / 2, y0 + Hh * 0.18, DIGITS[i], f, INK + (255,))
    return im.resize((w, int(w * 0.62)), Image.LANCZOS)

# ------------------------------------------------------------ 3) 주소창
FAKE = "deals-90off.xyz/claim"
TYPED = "type it yourself"
T_STRIKE, T_CLEAR, T_TYPE0, T_TYPE1, T_LOCK = 0.35, 0.70, 0.80, 1.55, 1.6
def _bar(w, t):
    W = w * SS; Hh = int(W * 0.17); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ow = max(4, W // 120)
    typing = t >= T_TYPE0; done = t >= T_LOCK
    d.rounded_rectangle((ow, ow, W - ow, Hh - ow), radius=Hh // 2, fill=(255, 255, 255, 255), outline=((GREEN if done else INK)) + (255,), width=ow * (2 if done else 1))
    ix, cy = Hh * 0.55, Hh / 2; r = Hh * 0.20
    if done:                                                            # 초록 자물쇠
        u = min(1.0, _pop((t - T_LOCK) / 0.3)); rr = r * u
        d.rounded_rectangle((ix - rr, cy - rr * 0.2, ix + rr, cy + rr * 1.0), radius=int(rr * 0.25), fill=GREEN + (255,))
        d.arc((ix - rr * 0.65, cy - rr * 1.15, ix + rr * 0.65, cy + rr * 0.3), 180, 360, fill=GREEN + (255,), width=max(3, int(rr * 0.28)))
    else:
        d.ellipse((ix - r, cy - r, ix + r, cy + r), outline=GREY + (255,), width=ow)
    f = _f(Hh * 0.36, FONT_B); tx = Hh * 1.05
    if not typing:
        a = 1.0 if t < T_CLEAR else 1 - (t - T_CLEAR) / (T_TYPE0 - T_CLEAR)
        d.text((tx, cy - Hh * 0.24), FAKE, font=f, fill=RED + (int(255 * a),))
        if t >= T_STRIKE:                                               # 빨간 줄로 그어 지움
            u = ease((t - T_STRIKE) / 0.25); tw = f.getlength(FAKE)
            d.line([(tx - 6, cy), (tx - 6 + (tw + 12) * u, cy)], fill=RED + (int(255 * a),), width=max(4, int(Hh * 0.07)))
    else:
        n = int(len(TYPED) * min(1.0, (t - T_TYPE0) / (T_TYPE1 - T_TYPE0))); s = TYPED[:n]
        d.text((tx, cy - Hh * 0.24), s, font=f, fill=INK + (255,))
        if not done or int(t * 4) % 2 == 0:                             # 깜빡이는 커서
            cx = tx + f.getlength(s) + 6; d.rectangle((cx, cy - Hh * 0.22, cx + max(3, ow), cy + Hh * 0.22), fill=BLUE + (255,))
    return im.resize((w, int(w * 0.17)), Image.LANCZOS)

# ------------------------------------------------------------ 화면에 얹기
def popup(area, kind, t):
    """area: PIL 그림(그림 영역). t: 연출 시작 뒤 지난 시간(초). 범위 밖이면 그대로 돌려줌"""
    if t < 0 or t >= DUR: return area
    mode = area.mode; W, H = area.size
    o = ease((t - OUT0) / (DUR - OUT0)) if t >= OUT0 else 0.0
    if kind == "keys":
        b = ease(t / 0.22) * (1 - o)
        out = (area.convert("RGB").filter(ImageFilter.GaussianBlur(22 * b)) if b > 0.01 else area.convert("RGB")).convert("RGBA")
        L = int(W * 0.50); cx, cy = W / 2, H / 2 - 120; al = min(1.0, t / 0.08) * (1 - o)
        if t < T_SPLIT:                                                 # 열쇠 하나(금색) — 갈라지기 직전 덜덜 떨림
            k = _scale(_key(L, GOLD), 0.3 + 0.7 * _pop(t / 0.35)); sh = 0
            if t > T_SPLIT - 0.3: sh = 9 * math.sin(t * 90) * (t - (T_SPLIT - 0.3)) / 0.3
            x, y = cx - k.width / 2 + sh, cy - k.height / 2
            _paste(out, _alpha(k, al), x, y)
        else:                                                           # 빨강·파랑·초록 3개로 갈라져 부채꼴
            u = _pop((t - T_SPLIT) / 0.45)
            for col, ang, dy in ((RED, 12, -1), (BLUE, 0, 0), (GREEN, -12, 1)):
                k = _key(int(L * 0.82), col)
                big = Image.new("RGBA", (k.width * 2 + 40, k.width * 2 + 40), (0, 0, 0, 0)); big.alpha_composite(k, (k.width + 20, big.height // 2 - k.height // 2))
                rot = big.rotate(ang * u, resample=Image.BICUBIC, center=(big.width / 2, big.height / 2))
                _paste(out, _alpha(rot, al), cx - L * 0.45 - big.width / 2, cy + dy * 115 * u - big.height / 2)
            if t < T_SPLIT + 0.12:                                      # 갈라지는 순간 번쩍
                fl = Image.new("RGBA", out.size, (255, 255, 255, int(150 * (1 - (t - T_SPLIT) / 0.12)))); out.alpha_composite(fl)
        if t >= T_KTAG: _pill_at(out, "ONE KEY EACH", 60, GREEN, W / 2, cy + 300, t - T_KTAG, 1 - o)
        return out.convert(mode)
    if kind == "code":                                                  # 흐림 없음, 아래에서 올라옴
        out = area.convert("RGBA"); cw = int(W * 0.74); card = _code_card(cw, t)
        u = _pop(t / 0.45); y = H - 60 - card.height * u - (card.height + 120) * o + (1 - u) * 80
        x = (W - card.width) / 2
        _shadow(out, int(x), int(y), card.width, card.height, a=110); _paste(out, card, x, y)
        if t >= T_OK: _pill_at(out, "CODE NEEDED", 58, BLUE, W / 2, y - 70, t - T_OK, 1 - o)
        return out.convert(mode)
    # address: 위에서 주소창이 내려옴, 배경 약하게 흐림
    b = ease(t / 0.22) * (1 - o)
    out = (area.convert("RGB").filter(ImageFilter.GaussianBlur(9 * b)) if b > 0.01 else area.convert("RGB")).convert("RGBA")
    bw = int(W * 0.88); bar = _bar(bw, t); u = _pop(t / 0.4)
    y = 150 - (bar.height + 200) * (1 - u) - (bar.height + 260) * o; x = (W - bar.width) / 2
    _shadow(out, int(x), int(y), bar.width, bar.height, r=bar.height // 2, a=120); _paste(out, bar, x, y)
    if T_STRIKE + 0.1 <= t < T_CLEAR + 0.15: _pill_at(out, "DON'T TAP", 54, RED, W / 2, y + bar.height + 70, t - T_STRIKE - 0.1, 1 - ease((t - T_CLEAR) / 0.15))
    if t >= T_LOCK: _pill_at(out, "TYPE IT", 58, GREEN, W / 2, y + bar.height + 70, t - T_LOCK, 1 - o)
    return out.convert(mode)

def sfx(sr, kind="keys"):
    """연출 한 번의 효과음(길이 DUR, float32). 종류마다 다른 소리"""
    x = np.zeros(int(sr * DUR), np.float32); rng = np.random.default_rng(25)
    def add(t0, s):
        k = int(sr * t0); s = s[:len(x) - k]; x[k:k + len(s)] += s.astype(np.float32)
    def tone(f, dur, dec, amp=0.22): t = np.arange(int(sr * dur)) / sr; return np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * amp
    def swish(dur, amp=0.08): t = np.arange(int(sr * dur)) / sr; return rng.standard_normal(len(t)) * np.sin(np.pi * t / dur) ** 2 * amp
    def click(amp=0.3): t = np.arange(int(sr * 0.03)) / sr; return rng.standard_normal(len(t)) * np.exp(-t * 260) * amp
    if kind == "keys":
        add(0.0, tone(520, 0.12, 26, 0.18))
        for k in range(6): add(T_SPLIT - 0.3 + 0.05 * k, tone(2200 + 150 * (k % 2), 0.03, 120, 0.08))  # 열쇠 달그락
        add(T_SPLIT, tone(2637, 0.6, 7, 0.16) + tone(3951, 0.6, 9, 0.08))          # '팅'
        add(T_SPLIT, swish(0.25, 0.10)); add(T_KTAG, tone(660, 0.18, 14, 0.18))
    elif kind == "code":
        add(0.0, swish(0.35, 0.10)); add(T_PW, tone(880, 0.12, 22, 0.16))
        for i, td in enumerate(T_DIG): add(td, click(0.22)); add(td, tone(1200 + 90 * i, 0.06, 60, 0.12))   # 숫자 찍힘
        add(T_OK, tone(988, 0.15, 12, 0.18)); add(T_OK + 0.12, tone(1318, 0.3, 9, 0.18))   # 띠-링
    else:
        add(0.0, swish(0.3, 0.09)); add(T_STRIKE, swish(0.22, 0.14))                # 쓱 긋기
        t = np.arange(int(sr * 0.2)) / sr; add(T_STRIKE + 0.1, np.sign(np.sin(2 * np.pi * 150 * t)) * 0.08 * np.exp(-t * 8))
        n = len(TYPED)
        for i in range(n): add(T_TYPE0 + (T_TYPE1 - T_TYPE0) * i / n, click(0.18))      # 타자
        add(T_LOCK, tone(1046, 0.2, 10, 0.18))
    return x

KINDS = ("keys", "code", "address")
if __name__ == "__main__":      # 확인용: 연출 3종을 시간별로 한 장에
    bg = Image.new("RGB", (1080, 1090), (150, 132, 112)); ImageDraw.Draw(bg).rectangle((0, 640, 1080, 1090), fill=(120, 96, 70))
    ts = [0.15, 0.5, 0.8, 1.0, 1.3, 1.6, 1.9, 2.2]; sheet = Image.new("RGB", (360 * len(ts), 363 * 3))
    for r, k in enumerate(KINDS):
        for c, t in enumerate(ts): sheet.paste(popup(bg, k, t).resize((360, 363)), (c * 360, r * 363))
    sheet.save(os.path.join(HERE, "preview", "_icons_check.jpg"), quality=88); print("ok", [float(np.abs(sfx(24000, k)).max()) for k in KINDS])

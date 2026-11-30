# 아이콘 연출 (1118-01 가짜 택배 문자) — STEP마다 서로 다른 방식(2026-11-16 지시: 복붙 느낌 금지, 둥근 게이지는 한 편에 한 번만 → 이번 편은 게이지 없음)
#  signup : 가운데 팝업 + 배경 강하게 흐림. 문자 말풍선이 "띠링" 뜨고 → "DID YOU SIGN UP?" → 빨간 "NO? DON'T TRUST IT" (말풍선이 살짝 흔들림)
#  link   : 배경 흐림 없음. 오른쪽에서 주소창이 밀려 들어와 가짜 주소가 한 글자씩 찍힘 → 빨간 "FAKE LINK" → 초록 진짜 주소 "usps.com" + "TYPE IT YOURSELF"
#  fee    : 배경 약하게 흐림. 왼쪽 위에서 가격표가 줄에 매달려 흔들리며 내려옴("SMALL FEE") → 뒤집히면 빨간 카드 면 "THEY WANT YOUR CARD"
#  효과음도 종류마다 다름(모두 직접 합성). 길이는 모두 DUR초.
# 쓰는 법: frame = popup(area_img, kind, t - T0) ; track += sfx(sr, kind) at T0
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
DUR, CH0, CH1, OUT0 = 2.2, 0.55, 1.25, 2.0
ORANGE, TEAL, NAVY, RIM, FACE, RED, GREEN, YELLOW = (255, 150, 40), (64, 205, 190), (28, 44, 58), (190, 196, 205), (245, 247, 250), (232, 60, 52), (46, 170, 90), (255, 214, 0)
BROWN = (196, 148, 96)
SS = 2
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def _pop(u): u = max(0.0, min(1.0, u)); return 1 - math.exp(-7 * u) * math.cos(11 * u)
def _f(s): return ImageFont.truetype(FONT, int(s))
def _ctext(d, cx, cy, t, f, fill):
    b = d.textbbox((0, 0), t, font=f); d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), t, font=f, fill=fill)
def _ltext(d, x, cy, t, f, fill):
    b = d.textbbox((0, 0), t, font=f); d.text((x - b[0], cy - (b[1] + b[3]) / 2), t, font=f, fill=fill)
def _alpha(im, al):
    if al >= 1: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * max(0.0, al)))); return im
def _scale(im, k): return im.resize((max(2, round(im.width * k)), max(2, round(im.height * k))), Image.LANCZOS)
def _paste(out, im, x, y):
    """화면 밖으로 나간 부분은 잘라서 얹음"""
    x, y = int(round(x)), int(round(y)); W, H = out.size
    x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, W - x), min(im.height, H - y)
    if x1 <= x0 or y1 <= y0: return
    out.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))
def _pill(text, size, fill, fg):
    f = _f(size * SS); tw = f.getlength(text); bw, bh = int(tw + size * SS * 1.1), int(size * SS * 1.7)
    im = Image.new("RGBA", (bw + 12 * SS, bh + 12 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3 * SS, 3 * SS, bw + 9 * SS, bh + 9 * SS), radius=bh // 2, fill=fill + (255,), outline=(0, 0, 0, 255), width=3 * SS)
    _ctext(d, im.width / 2, im.height / 2, text, f, fg + (255,))
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
def _box(d, cx, cy, s):
    """작은 택배 상자 그림(글자 없음)"""
    d.rounded_rectangle((cx - s, cy - s * 0.8, cx + s, cy + s * 0.8), radius=int(s * 0.12), fill=BROWN + (255,), outline=(120, 84, 48, 255), width=max(2, int(s * 0.07)))
    d.rectangle((cx - s * 0.16, cy - s * 0.8, cx + s * 0.16, cy + s * 0.8), fill=(226, 196, 150, 255))
    d.line((cx - s, cy - s * 0.25, cx + s, cy - s * 0.25), fill=(120, 84, 48, 255), width=max(2, int(s * 0.05)))

# ------------------------------------------------------------ 1) 문자 말풍선
def _bubble(W0):
    W = W0 * SS; Hh = int(W * 0.40); im = Image.new("RGBA", (W, Hh + int(W * 0.06)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(W * 0.10, Hh - 4), (W * 0.06, Hh + W * 0.055), (W * 0.20, Hh - 4)], fill=FACE + (255,), outline=(20, 24, 28, 255))
    d.rounded_rectangle((0, 0, W - 1, Hh - 1), radius=int(W * 0.07), fill=FACE + (255,), outline=(20, 24, 28, 255), width=W // 110)
    d.polygon([(W * 0.105, Hh - W // 110 - 2), (W * 0.075, Hh + W * 0.035), (W * 0.19, Hh - W // 110 - 2)], fill=FACE + (255,))
    _box(d, W * 0.15, Hh * 0.50, W * 0.085)
    _ltext(d, W * 0.28, Hh * 0.36, "Your package is waiting.", _f(W * 0.058), NAVY + (255,))
    f2 = _f(W * 0.050); t2 = "Tap the link to confirm"
    _ltext(d, W * 0.28, Hh * 0.66, t2, f2, (40, 110, 220, 255))
    d.line((W * 0.28, Hh * 0.66 + W * 0.034, W * 0.28 + f2.getlength(t2), Hh * 0.66 + W * 0.034), fill=(40, 110, 220, 255), width=max(2, W // 220))
    r = W * 0.035; cx, cy = W - r * 1.1, r * 1.1                      # 빨간 알림 점
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (255,), outline=(255, 255, 255, 255), width=W // 160)
    _ctext(d, cx, cy, "1", _f(W * 0.045), (255, 255, 255, 255))
    return im.resize((W0, int(W0 * im.height / im.width)), Image.LANCZOS)

# ------------------------------------------------------------ 2) 주소창
FAKE_URL, REAL_URL = "usps-pkg-help.top/pay", "usps.com"
T_TYPE0, T_TYPE1, T_FLAG, T_GOOD = 0.32, 0.98, 1.02, 1.50
def _urlbar(W0, t):
    W = W0 * SS; Hh = int(W * 0.135); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    good, flag = t >= T_GOOD, T_FLAG <= t < T_GOOD
    edge = GREEN if good else RED if flag else (20, 24, 28)
    d.rounded_rectangle((0, 0, W - 1, Hh - 1), radius=Hh // 2, fill=FACE + (255,), outline=edge + (255,), width=W // 90 if (good or flag) else W // 130)
    cx, cy, r = Hh * 0.62, Hh / 2, Hh * 0.26
    if good:                                                          # 초록 자물쇠
        d.rounded_rectangle((cx - r, cy - r * 0.35, cx + r, cy + r), radius=int(r * 0.25), fill=GREEN + (255,))
        d.arc((cx - r * 0.62, cy - r * 1.15, cx + r * 0.62, cy + r * 0.25), 180, 360, fill=GREEN + (255,), width=max(3, int(r * 0.3)))
    elif flag:                                                        # 빨간 경고 세모
        d.polygon([(cx, cy - r * 1.1), (cx - r * 1.15, cy + r), (cx + r * 1.15, cy + r)], fill=RED + (255,))
        _ctext(d, cx, cy + r * 0.22, "!", _f(r * 1.5), (255, 255, 255, 255))
    else:                                                             # 회색 지구본 대신 점
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(120, 128, 140, 255), width=max(3, int(r * 0.22)))
    f = _f(Hh * 0.44); x = Hh * 1.12
    if good:
        _ltext(d, x, cy, REAL_URL, f, GREEN + (255,))
    else:
        n = len(FAKE_URL) if t >= T_TYPE1 else max(0, int(len(FAKE_URL) * (t - T_TYPE0) / (T_TYPE1 - T_TYPE0)))
        s = FAKE_URL[:n]
        _ltext(d, x, cy, s, f, (RED if flag else NAVY) + (255,))
        tw = f.getlength(s)
        if not flag and int(t * 6) % 2 == 0: d.rectangle((x + tw + 4, cy - Hh * 0.24, x + tw + 4 + W // 200, cy + Hh * 0.24), fill=NAVY + (255,))   # 커서
        if flag:                                                      # 빨간 물결 밑줄
            y0 = cy + Hh * 0.30; pts = [(x + k, y0 + Hh * 0.035 * math.sin(k / (Hh * 0.05))) for k in range(0, int(tw), 4)]
            if len(pts) > 1: d.line(pts, fill=RED + (255,), width=max(3, W // 220))
    return im.resize((W0, int(W0 * 0.135)), Image.LANCZOS)

# ------------------------------------------------------------ 3) 가격표(앞: SMALL FEE / 뒤: 카드)
def _tag(W0, back):
    W = W0 * SS; Hh = int(W * 0.62); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = RED if back else YELLOW
    cut = W * 0.10
    d.polygon([(cut, 0), (W - cut, 0), (W - 1, cut), (W - 1, Hh - 1), (0, Hh - 1), (0, cut)], fill=col + (255,), outline=(0, 0, 0, 255))
    d.line([(cut, 0), (W - cut, 0), (W - 1, cut), (W - 1, Hh - 1), (0, Hh - 1), (0, cut), (cut, 0)], fill=(0, 0, 0, 255), width=W // 80)
    r = W * 0.035; d.ellipse((W / 2 - r, Hh * 0.10 - r, W / 2 + r, Hh * 0.10 + r), fill=(40, 40, 40, 255))        # 줄 구멍
    if not back:
        cr = Hh * 0.17; cx, cy = W * 0.20, Hh * 0.52                                                               # 동전
        d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=(255, 245, 190, 255), outline=(0, 0, 0, 255), width=W // 110)
        _ctext(d, cx, cy, "$", _f(cr * 1.35), (0, 0, 0, 255))
        _ltext(d, W * 0.37, Hh * 0.42, "SMALL FEE", _f(W * 0.098), (0, 0, 0, 255))
        _ltext(d, W * 0.37, Hh * 0.68, "to redeliver", _f(W * 0.066), (60, 50, 0, 255))
    else:
        x0, y0, x1, y1 = W * 0.08, Hh * 0.30, W * 0.36, Hh * 0.76                                                   # 카드 그림(숫자 없음)
        d.rounded_rectangle((x0, y0, x1, y1), radius=int(W * 0.025), fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=W // 130)
        d.rectangle((x0, y0 + (y1 - y0) * 0.22, x1, y0 + (y1 - y0) * 0.42), fill=(40, 40, 40, 255))
        d.rounded_rectangle((x0 + (x1 - x0) * 0.12, y0 + (y1 - y0) * 0.62, x0 + (x1 - x0) * 0.60, y0 + (y1 - y0) * 0.78), radius=4, fill=(170, 178, 190, 255))
        _ltext(d, W * 0.42, Hh * 0.40, "THEY WANT", _f(W * 0.082), (255, 255, 255, 255))
        _ltext(d, W * 0.42, Hh * 0.66, "YOUR CARD", _f(W * 0.094), (255, 255, 255, 255))
    return im.resize((W0, int(W0 * 0.62)), Image.LANCZOS)

# ------------------------------------------------------------ 화면에 얹기
def popup(area, kind, t):
    """area: PIL 그림(그림 영역). t: 연출 시작 뒤 지난 시간(초). 범위 밖이면 그대로 돌려줌"""
    if t < 0 or t >= DUR: return area
    mode = area.mode; W, H = area.size
    o = ease((t - OUT0) / (DUR - OUT0)) if t >= OUT0 else 0.0
    if kind == "signup":
        b = ease(t / 0.22) * (1 - o)
        out = (area.convert("RGB").filter(ImageFilter.GaussianBlur(22 * b)) if b > 0.01 else area.convert("RGB")).convert("RGBA")
        bub = _bubble(int(W * 0.74)); sc = (0.25 + 0.75 * _pop(t / 0.45)) * (1 - 0.2 * o); al = min(1.0, t / 0.08) * (1 - o)
        bub = _scale(bub, sc); cy = H // 2 - 150
        dx = 0
        if 0 <= t - CH1 < 0.3: dx = 14 * (1 - (t - CH1) / 0.3) * math.sin((t - CH1) * 70)
        _paste(out, _alpha(bub, al), (W - bub.width) / 2 + dx, cy - bub.height / 2)
        y = cy + int(W * 0.74 * 0.46) / 2 + 26
        if t >= CH0:
            p = _scale(_pill("DID YOU SIGN UP?", 54, NAVY, (255, 255, 255)), 0.6 + 0.4 * _pop((t - CH0) / 0.35))
            _paste(out, _alpha(p, min(1.0, (t - CH0) / 0.1) * (1 - o)), (W - p.width) / 2, y + 60 - p.height / 2)
        if t >= CH1:
            p = _scale(_pill("NO?  DON'T TRUST IT", 58, RED, (255, 255, 255)), 0.6 + 0.4 * _pop((t - CH1) / 0.35))
            _paste(out, _alpha(p, min(1.0, (t - CH1) / 0.1) * (1 - o)), (W - p.width) / 2, y + 190 - p.height / 2)
        return out.convert(mode)
    if kind == "link":                                        # 흐림 없음, 오른쪽에서 밀려 들어오는 주소창
        out = area.convert("RGBA"); bw = int(W * 0.88); bar = _urlbar(bw, t)
        xf = (W - bw) // 2; x = xf + (W - xf) * (1 - _pop(t / 0.42)) + (W - xf) * o; y = 165
        if 0 <= t - T_FLAG < 0.25: x += 12 * (1 - (t - T_FLAG) / 0.25) * math.sin((t - T_FLAG) * 80)
        sh = Image.new("RGBA", (bw + 60, bar.height + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((30, 30, bw + 30, bar.height + 30), radius=bar.height // 2, fill=(0, 0, 0, 130)); sh = sh.filter(ImageFilter.GaussianBlur(14))
        _paste(out, sh, x - 24, y - 18); _paste(out, bar, x, y)
        if T_FLAG <= t < T_GOOD:
            p = _scale(_pill("FAKE LINK", 54, RED, (255, 255, 255)), 0.6 + 0.4 * _pop((t - T_FLAG) / 0.3))
            _paste(out, p, x + bw / 2 - p.width / 2, y + bar.height + 22)
        elif t >= T_GOOD:
            p = _scale(_pill("TYPE IT YOURSELF", 54, GREEN, (255, 255, 255)), 0.6 + 0.4 * _pop((t - T_GOOD) / 0.3))
            _paste(out, p, x + bw / 2 - p.width / 2, y + bar.height + 22)
        return out.convert(mode)
    # fee: 줄에 매달려 흔들리며 내려오는 가격표 → 뒤집힘
    b = ease(t / 0.22) * (1 - o)
    out = (area.convert("RGB").filter(ImageFilter.GaussianBlur(8 * b)) if b > 0.01 else area.convert("RGB")).convert("RGBA")
    tw = int(W * 0.60); u = (t - CH0) / (CH1 - CH0)
    back = u >= 0.5; tag = _tag(tw, back)
    sx = 1.0 if (u <= 0 or u >= 1) else max(0.04, abs(math.cos(math.pi * u)))
    if sx < 1: tag = tag.resize((max(2, int(tag.width * sx)), tag.height), Image.LANCZOS)
    if 0 <= t - CH1 < 0.2: tag = _scale(tag, 1 + 0.07 * (1 - (t - CH1) / 0.2))
    px, py = W * 0.36, -30.0                                  # 줄이 걸린 점(화면 위 밖)
    L = (150 + 250 * ease(t / 0.4)) * (1 - o) + (-tag.height - 60) * o
    th = math.radians(34) * math.exp(-2.6 * t) * math.cos(6.5 * t)
    hx, hy = px + L * math.sin(th), py + L * math.cos(th)     # 가격표 구멍 자리
    rot = tag.rotate(-math.degrees(th), resample=Image.BICUBIC, expand=True)
    # 회전 뒤 구멍 위치(가격표 가운데 기준으로 계산)
    ox, oy = 0.0, -(tag.height / 2 - tag.height * 0.10); c, s = math.cos(th), math.sin(th)
    qx, qy = ox * c - oy * s, ox * s + oy * c
    d = ImageDraw.Draw(out); d.line((px, py, hx, hy), fill=(20, 20, 20, 255), width=5)
    _paste(out, rot, hx - (rot.width / 2 + qx), hy - (rot.height / 2 + qy))
    return out.convert(mode)

def sfx(sr, kind="signup"):
    """연출 한 번의 효과음(길이 DUR, float32). 종류마다 다른 소리"""
    x = np.zeros(int(sr * DUR), np.float32); rng = np.random.default_rng(18)
    def add(t0, s):
        k = int(sr * t0); s = s[:len(x) - k]; x[k:k + len(s)] += s.astype(np.float32)
    def tone(f, dur, dec, amp=0.22): t = np.arange(int(sr * dur)) / sr; return np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * amp
    def swish(dur, amp=0.08): t = np.arange(int(sr * dur)) / sr; return rng.standard_normal(len(t)) * np.sin(np.pi * t / dur) ** 2 * amp
    if kind == "signup":
        add(0.02, tone(1175, 0.22, 14, 0.24)); add(0.15, tone(1568, 0.30, 11, 0.24))                 # 문자 알림 "띠링"
        add(CH0, tone(880, 0.10, 30, 0.16))                                                          # 질문 "톡"
        for k, f in enumerate((330, 247)):                                                           # 아니요 "뚜-뚜"(내려가는 두 음)
            t = np.arange(int(sr * 0.16)) / sr
            add(CH1 + k * 0.17, (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 3 * f * t)) * np.minimum(1, t / 0.01) * np.exp(-t * 9) * 0.26)
    elif kind == "link":
        add(0.0, swish(0.24))                                                                        # 밀려 들어오는 스윽
        n = len(FAKE_URL)
        for i in range(n):                                                                           # 자판 "타다닥"
            t = np.arange(int(sr * 0.03)) / sr
            add(T_TYPE0 + (T_TYPE1 - T_TYPE0) * i / n, rng.standard_normal(len(t)) * np.exp(-t * 220) * 0.16 + tone(1800 + 300 * (i % 3), 0.03, 200, 0.05)[:len(t)])
        t = np.arange(int(sr * 0.22)) / sr                                                           # 경고 "삐빅"(낮게 두 번)
        bz = np.sign(np.sin(2 * np.pi * 185 * t)) * 0.10 * (np.sin(2 * np.pi * 4.5 * t) > 0) * np.exp(-t * 3)
        add(T_FLAG, bz)
        add(T_GOOD, tone(1319, 0.28, 12, 0.2)); add(T_GOOD + 0.09, tone(1760, 0.34, 10, 0.2))        # 진짜 주소 "띠링"
    else:
        add(0.0, swish(0.3, 0.07))                                                                   # 내려오는 스윽
        add(0.30, tone(2637, 0.18, 22, 0.16)); add(0.30, tone(3520, 0.14, 28, 0.10))                 # 동전 "챙"
        t = np.arange(int(sr * (CH1 - CH0))) / sr                                                    # 뒤집히는 "휘릭"
        f = 500 + 1400 * (t / t[-1]); nz = rng.standard_normal(len(t)); ph = 2 * np.pi * np.cumsum(f) / sr
        add(CH0, (0.6 * nz * 0.12 + np.sin(ph) * 0.07) * np.sin(np.pi * t / t[-1]) ** 2)
        t2 = np.arange(int(sr * 0.32)) / sr                                                          # 카드 면 "둥"
        add(CH1, np.sin(2 * np.pi * (120 * t2 - 60 * t2 ** 2)) * np.exp(-t2 * 13) * 0.5 + rng.standard_normal(len(t2)) * np.exp(-t2 * 150) * 0.15)
    return x

KINDS = ("signup", "link", "fee")
if __name__ == "__main__":      # 확인용: 연출 3종을 시간별로 한 장에
    bg = Image.new("RGB", (1080, 1090), (150, 132, 112)); ImageDraw.Draw(bg).rectangle((0, 640, 1080, 1090), fill=(120, 96, 70))
    ts = [0.15, 0.5, 0.9, 1.15, 1.4, 1.7, 2.1]; sheet = Image.new("RGB", (360 * len(ts), 363 * 3))
    for r, k in enumerate(KINDS):
        for c, t in enumerate(ts): sheet.paste(popup(bg, k, t).resize((360, 363)), (c * 360, r * 363))
    sheet.save(os.path.join(HERE, "_icons_check.jpg"), quality=88); print("ok", [float(np.abs(sfx(24000, k)).max()) for k in KINDS])

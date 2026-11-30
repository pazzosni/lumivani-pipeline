# 아이콘 연출 (1117-01) — 2026-11-16 사용자 지시: STEP마다 연출을 조금씩 다르게(1116-01은 3번 다 같아 복붙한 느낌)
#  counter  : 가운데 팝업 + 배경 강하게 흐림. 시계가 청록→빨강으로 차오르며 0→2 HR, 다 차면 빨간 "NOT SAFE" 도장이 쾅
#  calendar : 배경 흐림 없음. 위에서 달력 카드가 내려와 날짜 4칸이 하나씩 채워지고 "= 4 DAYS IN THE FRIDGE"
#  water    : 왼쪽에서 물통이 밀려 들어옴 + 배경 약하게 흐림. 따뜻한 물(주황)이 빠지고 찬물(청록)이 차오른 뒤 "NEW EVERY 30 MIN" (둥근 고리 연출은 1번 시계와 겹쳐 뺌)
#  효과음도 종류마다 다름(모두 직접 합성). 길이는 모두 DUR초.
# 쓰는 법: frame = popup(area_img, kind, t - T0) ; track += sfx(sr, kind) at T0
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
DUR, CH0, CH1, OUT0 = 2.2, 0.55, 1.25, 2.0
ORANGE, TEAL, NAVY, RIM, FACE, RED = (255, 150, 40), (64, 205, 190), (28, 44, 58), (190, 196, 205), (245, 247, 250), (232, 60, 52)
SS = 2
def _mix(a, b, u): return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def _pop(u): u = max(0.0, min(1.0, u)); return 1 - math.exp(-7 * u) * math.cos(11 * u)
def _f(s): return ImageFont.truetype(FONT, int(s))
def _ctext(d, cx, cy, t, f, fill):
    b = d.textbbox((0, 0), t, font=f); d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), t, font=f, fill=fill)
def _down(im, S): return im.resize((S, int(S * im.height / im.width)), Image.LANCZOS)

# ------------------------------------------------------------ 1) 시계: 0 → 2 HR, 청록 → 빨강, 다 차면 NOT SAFE 도장
def _clock(S0, u, stamp):
    S = S0 * SS; c = S // 2; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = int(S * 0.46); d.ellipse((c - r, c - r, c + r, c + r), fill=FACE + (255,), outline=RIM + (255,), width=S // 60)
    r2 = int(S * 0.37); d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=NAVY + (255,))
    for i in range(12):
        a = math.radians(i * 30 - 90); ra, rb = S * 0.40, S * 0.435
        d.line((c + ra * math.cos(a), c + ra * math.sin(a), c + rb * math.cos(a), c + rb * math.sin(a)), fill=(120, 128, 140, 255), width=S // 90)
    col = _mix(TEAL, RED, u)
    r3 = int(S * 0.33)
    if u > 0.001: d.pieslice((c - r3, c - r3, c + r3, c + r3), -90, -90 + 360 * u, fill=col + (255,))
    a = math.radians(-90 + 360 * u)
    kx, ky = c + r3 * math.cos(a), c + r3 * math.sin(a); k = S * 0.035      # 바늘 대신 테두리를 도는 흰 점(숫자를 가리지 않게)
    d.ellipse((kx - k, ky - k, kx + k, ky + k), fill=(255, 255, 255, 255), outline=NAVY + (255,), width=S // 120)
    n = min(2, int(u * 2 + 0.001)) if u < 1 else 2
    _ctext(d, c, c - S * 0.035, str(n), _f(S * 0.26), (255, 255, 255, 255))
    _ctext(d, c, c + S * 0.17, "HR", _f(S * 0.075), (255, 255, 255, 255))
    if stamp > 0:                                             # 빨간 NOT SAFE 도장(크게 시작해 쾅 하고 줄어듦)
        f = _f(S * 0.115); t = "NOT SAFE"; tw = f.getlength(t); bw, bh = int(tw + S * 0.12), int(S * 0.19)
        st = Image.new("RGBA", (bw + 8 * SS, bh + 8 * SS), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((2 * SS, 2 * SS, bw + 6 * SS, bh + 6 * SS), radius=bh // 4, fill=RED + (255,), outline=(255, 255, 255, 255), width=S // 70)
        _ctext(sd, st.width / 2, st.height / 2, t, f, (255, 255, 255, 255))
        k = 1 + 0.45 * (1 - ease(min(1.0, stamp / 0.5)))
        st = st.rotate(9, resample=Image.BICUBIC, expand=True)
        st = st.resize((int(st.width * k), int(st.height * k)), Image.LANCZOS)
        al = min(1.0, stamp / 0.25)
        if al < 1: st.putalpha(st.split()[3].point(lambda v: int(v * al)))
        PW = int(S * 1.5); wide = Image.new("RGBA", (PW, S), (0, 0, 0, 0)); wide.alpha_composite(im, ((PW - S) // 2, 0))     # 도장이 시계보다 넓어도 잘리지 않게 넓은 판에 얹음
        wide.alpha_composite(st, (max(0, PW // 2 - st.width // 2), max(0, min(S - st.height, int(S * 0.70) - st.height // 2))))
        return wide.resize((int(S0 * 1.5), S0), Image.LANCZOS)
    return _down(im, S0)

# ------------------------------------------------------------ 2) 달력 카드: 날짜 4칸이 하나씩 채워짐
def _calendar(W0, u, done):
    """폭 W0, 세로는 약 0.62배. u: 0..1 (채워진 칸 수 = u*4), done: 0..1 아래 글자 등장"""
    W = W0 * SS; Hh = int(W * 0.62); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, Hh - 1), radius=int(W * 0.06), fill=FACE + (255,), outline=(20, 24, 28, 255), width=W // 110)
    hh = int(Hh * 0.27)
    d.rounded_rectangle((W // 110, W // 110, W - 1 - W // 110, hh), radius=int(W * 0.05), fill=NAVY + (255,))
    d.rectangle((W // 110, hh // 2, W - 1 - W // 110, hh), fill=NAVY + (255,))
    _ctext(d, W / 2, hh / 2 + W * 0.004, "16 LB TURKEY", _f(W * 0.085), (255, 255, 255, 255))
    n = 4; gap = W * 0.035; bw = (W - gap * (n + 1)) / n; y0 = hh + Hh * 0.07; bh = Hh * 0.36
    for i in range(n):
        x0 = gap + i * (bw + gap); k = max(0.0, min(1.0, u * n - i))
        d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=int(W * 0.03), fill=(226, 231, 238, 255))
        if k > 0:
            s = 0.6 + 0.4 * _pop(k); cx, cy = x0 + bw / 2, y0 + bh / 2
            d.rounded_rectangle((cx - bw / 2 * s, cy - bh / 2 * s, cx + bw / 2 * s, cy + bh / 2 * s), radius=int(W * 0.03), fill=TEAL + (255,))
            _ctext(d, cx, cy - bh * 0.10, str(i + 1), _f(W * 0.115 * s), (12, 20, 22, 255))
            _ctext(d, cx, cy + bh * 0.28, "DAY", _f(W * 0.042 * s), (12, 20, 22, 255))
        else:
            _ctext(d, x0 + bw / 2, y0 + bh / 2, str(i + 1), _f(W * 0.10), (170, 178, 190, 255))
    if done > 0:
        t = "= 4 DAYS IN THE FRIDGE"; f = _f(W * 0.068)
        tx = Image.new("RGBA", (W, int(Hh * 0.22)), (0, 0, 0, 0)); _ctext(ImageDraw.Draw(tx), W / 2, tx.height / 2, t, f, NAVY + (255,))
        al = min(1.0, done / 0.4)
        if al < 1: tx.putalpha(tx.split()[3].point(lambda v: int(v * al)))
        im.alpha_composite(tx, (0, int(Hh * 0.765)))
    return im.resize((W0, int(W0 * 0.62)), Image.LANCZOS)

# ------------------------------------------------------------ 3) 물방울: 주황(WARM) → 청록(COLD) + 30분 고리
def _water(S0, u, ring):
    S = S0 * SS; c = S // 2; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = int(S * 0.46); d.ellipse((c - r, c - r, c + r, c + r), fill=NAVY + (255,), outline=FACE + (255,), width=S // 40)
    rr = int(S * 0.385); box = (c - rr, c - rr, c + rr, c + rr); wd = S // 18
    d.arc(box, 0, 360, fill=(70, 90, 108, 255), width=wd)
    if ring > 0.001:
        d.arc(box, -90, -90 + 360 * ring, fill=TEAL + (255,), width=wd)
        a = math.radians(-90 + 360 * ring); kx, ky = c + (rr - wd / 2) * math.cos(a), c + (rr - wd / 2) * math.sin(a); k = wd * 0.75
        d.ellipse((kx - k, ky - k, kx + k, ky + k), fill=(255, 255, 255, 255))
    col = _mix(ORANGE, TEAL, u)
    # 물방울(위가 뾰족, 아래가 둥근 모양)
    dr = S * 0.20; cy = c + S * 0.03; top = cy - S * 0.33
    pts = [(c, top)]
    for i in range(0, 181, 6):
        a = math.radians(i - 0); pts.append((c + dr * math.cos(a), cy + dr * math.sin(a)))
    ang = math.asin(min(1.0, dr / (cy - top)))
    pts = [(c, top)] + [(c + dr * math.cos(math.radians(t)), cy + dr * math.sin(math.radians(t))) for t in np.linspace(-math.degrees(math.pi / 2 - ang) , 180 + math.degrees(math.pi / 2 - ang), 60)]
    d.polygon(pts, fill=col + (255,))
    lab = "COLD" if u >= 0.5 else "WARM"
    al = int(255 * abs(2 * u - 1) ** 0.6) if 0 < u < 1 else 255
    tx = Image.new("RGBA", (S, S), (0, 0, 0, 0)); _ctext(ImageDraw.Draw(tx), c, cy + dr * 0.25, lab, _f(S * 0.072), (12, 20, 22, al)); im = Image.alpha_composite(im, tx)
    return _down(im, S0)

# ------------------------------------------------------------ 3-b) 물통: 따뜻한 물(주황)이 빠지고 찬물(청록)이 차오름 — 2026-11-16 사용자 지시로 둥근 고리 연출 대신 사용(1번 시계와 겹치지 않게)
T_DRAIN0, T_DRAIN1, T_FILL1 = 0.50, 0.90, 1.30
def _tank(W0, t):
    W = W0 * SS; Hh = int(W * 1.02); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, Hh - 1), radius=int(W * 0.08), fill=NAVY + (255,), outline=FACE + (255,), width=W // 60)
    cold = t >= T_DRAIN1
    col = TEAL if cold else ORANGE
    _ctext(d, W / 2, Hh * 0.115, "COLD WATER" if cold else "WARM WATER", _f(W * 0.105), col + (255,))
    gx0, gx1, gy0, gy1 = W * 0.14, W * 0.86, Hh * 0.23, Hh * 0.90                     # 유리 통 안쪽
    d.rounded_rectangle((gx0, gy0, gx1, gy1), radius=int(W * 0.05), fill=(44, 62, 78, 255))
    if t < T_DRAIN0: lv = 0.82
    elif t < T_DRAIN1: lv = 0.82 - 0.74 * ease((t - T_DRAIN0) / (T_DRAIN1 - T_DRAIN0))
    else: lv = 0.08 + 0.74 * ease((t - T_DRAIN1) / (T_FILL1 - T_DRAIN1))
    top = gy1 - (gy1 - gy0) * lv; amp = Hh * 0.012 * (1.0 if T_DRAIN0 < t < T_FILL1 + 0.3 else 0.5)
    pts = [(gx0 + (gx1 - gx0) * k / 40, top + amp * math.sin(k / 40 * 4 * math.pi + t * 14)) for k in range(41)]
    liq = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); ld = ImageDraw.Draw(liq)
    ld.polygon(pts + [(gx1, gy1), (gx0, gy1)], fill=col + (255,))
    mask = Image.new("L", (W, Hh), 0); ImageDraw.Draw(mask).rounded_rectangle((gx0, gy0, gx1, gy1), radius=int(W * 0.05), fill=255)
    im.paste(liq, (0, 0), Image.composite(liq.split()[3], Image.new("L", (W, Hh), 0), mask))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((gx0, gy0, gx1, gy1), radius=int(W * 0.05), outline=FACE + (255,), width=W // 70)
    if cold and lv > 0.35:                                                              # 찬물이 차면 눈꽃 표시
        cx, cy, r = W / 2, (top + gy1) / 2 + Hh * 0.01, W * 0.10 * min(1.0, (lv - 0.35) / 0.3)
        for k in range(3):
            a = math.radians(k * 60); dx, dy = r * math.cos(a), r * math.sin(a)
            d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=(255, 255, 255, 255), width=max(2, W // 55))
    elif not cold and lv > 0.35:                                                        # 따뜻한 물: 김 세 줄
        for k in (-1, 0, 1):
            x = W / 2 + k * W * 0.13; y0 = top - Hh * 0.02
            d.line([(x + W * 0.02 * math.sin(j / 2 + t * 6 + k), y0 - j * Hh * 0.012) for j in range(9)], fill=(255, 255, 255, 200), width=max(2, W // 70))
    return im.resize((W0, int(W0 * 1.02)), Image.LANCZOS)

def _pill(text, size, fill, fg):
    f = _f(size * SS); tw = f.getlength(text); bw, bh = int(tw + size * SS * 1.1), int(size * SS * 1.7)
    im = Image.new("RGBA", (bw + 12 * SS, bh + 12 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3 * SS, 3 * SS, bw + 9 * SS, bh + 9 * SS), radius=bh // 2, fill=fill + (255,), outline=(0, 0, 0, 255), width=3 * SS)
    _ctext(d, im.width / 2, im.height / 2, text, f, fg + (255,))
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)

# ------------------------------------------------------------ 화면에 얹기
def _alpha(im, al):
    if al >= 1: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * max(0.0, al)))); return im

def popup(area, kind, t):
    """area: PIL 그림(그림 영역). t: 연출 시작 뒤 지난 시간(초). 범위 밖이면 그대로 돌려줌"""
    if t < 0 or t >= DUR: return area
    mode = area.mode; W, H = area.size
    o = ease((t - OUT0) / (DUR - OUT0)) if t >= OUT0 else 0.0
    u = ease((t - CH0) / (CH1 - CH0))
    if kind == "calendar":                                    # 흐림 없음, 위에서 내려오는 카드
        cw = int(W * 0.56); card = _calendar(cw, min(1.0, max(0.0, (t - CH0) / (CH1 - CH0))), max(0.0, t - CH1 - 0.05))
        yin = _pop(t / 0.5); y = int(-card.height + (150 + card.height) * yin - (150 + card.height) * o)
        sh = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((30, 30, card.width + 30, card.height + 30), radius=40, fill=(0, 0, 0, 120)); sh = sh.filter(ImageFilter.GaussianBlur(16))
        out = area.convert("RGBA"); x = 40          # 왼쪽 위(루미 얼굴을 가리지 않는 자리)
        if y + card.height > 0:
            if y - 16 >= 0: out.alpha_composite(sh, (x - 22, y - 16))
            if y >= 0: out.alpha_composite(card, (x, y))
            else: out.alpha_composite(card.crop((0, -y, card.width, card.height)), (x, 0))
        return out.convert(mode)
    if kind == "water":                                       # 왼쪽에서 밀려 들어오는 물통(약한 흐림) — 둥근 고리 없음
        b = ease(t / 0.22) * (1 - o)
        out = (area.convert("RGB").filter(ImageFilter.GaussianBlur(8 * b)) if b > 0.01 else area.convert("RGB")).convert("RGBA")
        tw = int(W * 0.50); ic = _tank(tw, t)
        x = int(-tw + (60 + tw) * _pop(t / 0.45) - (60 + tw) * o); y = (H - ic.height) // 2 - 30
        if x + tw > 0:
            if x >= 0: out.alpha_composite(ic, (x, y))
            else: out.alpha_composite(ic.crop((-x, 0, tw, ic.height)), (0, y))
        if t >= T_FILL1:                                      # 다 차면 아래 알약
            p = _pill("NEW EVERY 30 MIN", 46, (255, 214, 0), (0, 0, 0)); k = _pop((t - T_FILL1) / 0.35)
            p = p.resize((max(2, int(p.width * (0.6 + 0.4 * k))), max(2, int(p.height * (0.6 + 0.4 * k)))), Image.LANCZOS)
            px = max(0, x + tw // 2 - p.width // 2)
            if x + tw > 0: out.alpha_composite(_alpha(p, 1 - o), (px, y + ic.height + 18))
        return out.convert(mode)
    blur_max = 22 if kind == "counter" else 10
    b = ease(t / 0.22) * (1 - o); sc = (0.25 + 0.75 * _pop(t / 0.45)) * (1 - 0.2 * o); al = min(1.0, t / 0.08) * (1 - o)
    out = area.convert("RGB").filter(ImageFilter.GaussianBlur(blur_max * b)) if b > 0.01 else area.convert("RGB")
    out = out.convert("RGBA"); size = int(W * (0.50 if kind == "counter" else 0.46))
    if kind == "counter":
        ic = _clock(size, u, max(0.0, t - CH1))
        if 0 <= t - CH1 < 0.18:                               # 도장이 찍히는 순간 살짝 흔들림
            k = 1 - (t - CH1) / 0.18; sc *= 1 + 0.05 * k
    else:
        ic = _water(size, u, min(1.0, max(0.0, (t - 0.35) / (CH1 + 0.25 - 0.35))))
        if t >= CH1 + 0.25: sc *= 1 + 0.06 * math.sin(math.pi * min(1.0, (t - CH1 - 0.25) / 0.25))
    ic = ic.resize((max(2, round(ic.width * sc)), max(2, round(ic.height * sc))), Image.LANCZOS)
    cy = H // 2 - (0 if kind == "counter" else 40)
    out.alpha_composite(_alpha(ic, al), ((W - ic.width) // 2, cy - ic.height // 2))
    if kind == "water" and t >= 0.35:                         # 아래 알약: 0 → 30 MIN
        n = int(round(30 * min(1.0, max(0.0, (t - 0.35) / (CH1 + 0.25 - 0.35)))))
        p = _pill(f"EVERY {n} MIN" if n >= 30 else f"{n} MIN", 54, (255, 214, 0), (0, 0, 0))
        out.alpha_composite(_alpha(p, min(1.0, (t - 0.35) / 0.15) * (1 - o)), ((W - p.width) // 2, cy + int(size * 0.5) + 26))
    return out.convert(mode)

def sfx(sr, kind="counter"):
    """연출 한 번의 효과음(길이 DUR, float32). 종류마다 다른 소리"""
    x = np.zeros(int(sr * DUR), np.float32)
    def add(t0, s):
        k = int(sr * t0); s = s[:len(x) - k]; x[k:k + len(s)] += s.astype(np.float32)
    def tone(f, dur, dec, amp=0.22): t = np.arange(int(sr * dur)) / sr; return np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * amp
    if kind == "counter":
        tt = np.arange(int(sr * 0.16)) / sr; f = 300 + 620 * np.exp(-tt * 38); ph = 2 * np.pi * np.cumsum(f) / sr
        s = np.sin(ph) * np.exp(-tt * 30) * 0.5; s[:20] *= np.linspace(0, 1, 20); add(0, s)                       # 팝
        for i in range(8): add(CH0 + (CH1 - CH0) * i / 8, tone(900 + 90 * i, 0.035, 120, 0.2))                     # 올라가는 틱
        t2 = np.arange(int(sr * 0.30)) / sr                                                                        # 쾅(낮은 도장 소리)
        th = np.sin(2 * np.pi * (140 * t2 - 90 * t2 ** 2)) * np.exp(-t2 * 16) * 0.6 + np.random.default_rng(3).standard_normal(len(t2)) * np.exp(-t2 * 160) * 0.25
        add(CH1, th)
    elif kind == "calendar":
        t0 = np.arange(int(sr * 0.22)) / sr; add(0.02, np.random.default_rng(5).standard_normal(len(t0)) * np.sin(np.pi * t0 / 0.22) ** 2 * 0.07)   # 내려오는 스윽
        for i in range(4):                                                                                         # 톡 톡 톡 톡(나무 실로폰 같은 음, 점점 높게)
            tk = CH0 + (CH1 - CH0) * i / 4; add(tk, tone(660 * (1.122 ** (i * 2)), 0.12, 30, 0.28)); add(tk, tone(1320 * (1.122 ** (i * 2)), 0.06, 60, 0.08))
        add(CH1 + 0.05, tone(1568, 0.3, 12, 0.2) + tone(2093, 0.3, 14, 0.12))                                       # 딩
    else:
        t0 = np.arange(int(sr * 0.22)) / sr; add(0.0, np.random.default_rng(9).standard_normal(len(t0)) * np.sin(np.pi * t0 / 0.22) ** 2 * 0.08)      # 스윽
        t1 = np.arange(int(sr * (T_DRAIN1 - T_DRAIN0))) / sr; f1 = 520 - 330 * (t1 / t1[-1]); ph1 = 2 * np.pi * np.cumsum(f1) / sr
        add(T_DRAIN0, np.sin(ph1) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t1)) * np.sin(np.pi * t1 / t1[-1]) * 0.22)                              # 꿀렁꿀렁 빠지는 소리(음이 내려감)
        t2 = np.arange(int(sr * (T_FILL1 - T_DRAIN1))) / sr; f2 = 260 + 620 * (t2 / t2[-1]) ** 1.5; ph2 = 2 * np.pi * np.cumsum(f2) / sr
        add(T_DRAIN1, np.sin(ph2) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t2)) * np.sin(np.pi * t2 / t2[-1]) * 0.22)                              # 차오르는 소리(음이 올라감)
        add(T_FILL1, tone(1047, 0.35, 10, 0.2)); add(T_FILL1, tone(1568, 0.35, 12, 0.12))                                                         # 딩
    return x

KINDS = ("counter", "calendar", "water")
if __name__ == "__main__":      # 확인용: 연출 3종을 0.3초 간격으로 한 장에
    bg = Image.new("RGB", (540, 545), (120, 110, 100)); ImageDraw.Draw(bg).rectangle((0, 300, 540, 545), fill=(90, 80, 70))
    ts = [0.15, 0.5, 0.9, 1.3, 1.7, 2.1]; sheet = Image.new("RGB", (540 * len(ts), 545 * 3))
    for r, k in enumerate(KINDS):
        for c, t in enumerate(ts): sheet.paste(popup(bg.resize((1080, 1090)), k, t).resize((540, 545)), (c * 540, r * 545))
    sheet.save(os.path.join(HERE, "_icons_check.jpg"), quality=88); print("ok", [float(np.abs(sfx(24000, k)).max()) for k in KINDS])

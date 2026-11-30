# 아이콘 팝업 연출 (2026-11-15 사용자 확정) — 코드로 그린 아이콘이 화면 가운데에 뜨고 "처음 상태 → 바꾼 상태"로 바뀜
#  - 떠 있는 동안 배경은 부드럽게 흐림(반지름 22, 어둡게 하지 않음)
#  - 효과음: 등장 "팝" / 바뀌는 동안 "틱틱틱" / 다 바뀌면 "딩" (모두 직접 합성)
#  - 한 번에 2.2초: 등장 T0 → 바뀜 T0+0.7~1.15 → 머묾 → 사라짐 T0+2.0~2.2
# 쓰는 법: from icon_fx import popup, sfx, DUR ;  frame = popup(area_img, kind, t - T0) ; track += sfx(sr) at T0
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
DUR, CH0, CH1, OUT0 = 2.2, 0.70, 1.15, 2.0
BLUR, ICON_FRAC = 22, 0.48
ORANGE, TEAL, NAVY, RIM, FACE = (255, 150, 40), (64, 205, 190), (28, 44, 58), (190, 196, 205), (245, 247, 250)
def _mix(a, b, u): return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def _pop(u): u = max(0.0, min(1.0, u)); return 1 - math.exp(-7 * u) * math.cos(11 * u)
def _f(s): return ImageFont.truetype(FONT, int(s))
def _ctext(d, cx, cy, t, f, fill):
    b = d.textbbox((0, 0), t, font=f); d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), t, font=f, fill=fill)

def _dial(S, u, v0, v1, lo, hi):
    """둥근 다이얼(온도조절기·온수기 공통): 값 v0 → v1, 호 길이는 값에 비례"""
    c = S // 2; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = int(S * 0.46); d.ellipse((c - r, c - r, c + r, c + r), fill=FACE + (255,), outline=RIM + (255,), width=S // 60)
    r2 = int(S * 0.36); d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=NAVY + (255,))
    for i in range(25):
        a = math.radians(135 + i * 270 / 24); ra, rb = S * 0.40, S * (0.435 if i % 4 == 0 else 0.42)
        d.line((c + ra * math.cos(a), c + ra * math.sin(a), c + rb * math.cos(a), c + rb * math.sin(a)), fill=(120, 128, 140, 255), width=S // 110)
    col = _mix(ORANGE, TEAL, u); val = v0 + (v1 - v0) * u
    end = 135 + 270 * (val - lo) / (hi - lo)
    r3 = int(S * 0.29); box = (c - r3, c - r3, c + r3, c + r3)
    d.arc(box, 135, 45, fill=(70, 90, 108, 255), width=S // 22); d.arc(box, 135, end, fill=col + (255,), width=S // 22)
    a = math.radians(end); kx, ky = c + r3 * math.cos(a), c + r3 * math.sin(a); k = S // 26
    d.ellipse((kx - k, ky - k, kx + k, ky + k), fill=(255, 255, 255, 255))
    t = f"{round(val)}°"; n = len(str(round(val)))
    _ctext(d, c + S * 0.012, c - S * 0.03, t, _f(S * (0.20 if n == 2 else 0.155)), (255, 255, 255, 255))
    _ctext(d, c, c + S * 0.135, "F", _f(S * 0.062), col + (255,))
    return im

def _thermostat(S, u): return _dial(S, u, 68, 60, 50, 74)

def _heater(S, u):
    """온수기: 흰 원통 + 가운데 다이얼(140 → 120)"""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S // 2
    x0, x1, y0, y1 = int(S * 0.20), int(S * 0.80), int(S * 0.10), int(S * 0.95)
    for px in (0.36, 0.64):                                   # 위쪽 배관 2개
        d.rounded_rectangle((S * px - S * 0.025, S * 0.02, S * px + S * 0.025, y0 + S * 0.03), radius=S * 0.02, fill=(150, 158, 168, 255))
    d.rounded_rectangle((x0, y0, x1, y1), radius=int(S * 0.09), fill=FACE + (255,), outline=RIM + (255,), width=S // 60)
    d.line((x0 + S * 0.03, y0 + S * 0.12, x1 - S * 0.03, y0 + S * 0.12), fill=RIM + (255,), width=S // 90)
    d.line((x0 + S * 0.03, y1 - S * 0.10, x1 - S * 0.03, y1 - S * 0.10), fill=RIM + (255,), width=S // 90)
    ds = int(S * 0.56); dial = _dial(ds * 1, u, 140, 120, 100, 160)
    im.alpha_composite(dial, (c - ds // 2, int(S * 0.545) - ds // 2))
    return im

def _fan(S, u):
    """천장 선풍기(아래에서 본 모습): 날개 5개 + 도는 방향 화살표. u=0 반시계(주황) → u=1 시계(청록) + LOW"""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S // 2
    r = int(S * 0.46); d.ellipse((c - r, c - r, c + r, c + r), fill=NAVY + (255,), outline=FACE + (255,), width=S // 40)
    spin = (-70 * (1 - u) + 70 * u) * (0.5 + 0.5 * math.sin(u * math.pi)) if 0 < u < 1 else 0   # 바뀌는 동안 날개가 살짝 돎
    for i in range(5):
        a = math.radians(i * 72 - 90 + spin); bl = Image.new("RGBA", (S, S), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
        bd.rounded_rectangle((c - S * 0.045, c - S * 0.30, c + S * 0.045, c - S * 0.06), radius=S * 0.04, fill=FACE + (255,))
        im.alpha_composite(bl.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC, center=(c, c)))
    d.ellipse((c - S * 0.085, c - S * 0.085, c + S * 0.085, c + S * 0.085), fill=FACE + (255,), outline=RIM + (255,), width=S // 80)
    col = _mix(ORANGE, TEAL, u); r4 = int(S * 0.385); box = (c - r4, c - r4, c + r4, c + r4); wd = S // 20
    flip = u >= 0.5; al = int(255 * abs(2 * u - 1) ** 0.6) if 0 < u < 1 else 255          # 가운데에서 잠깐 사라졌다가 반대로
    for a0 in (200, 20):                                       # 화살표 호 2개(화면 좌표: 각도는 시계 방향으로 커짐)
        a1 = a0 + 120; ov = Image.new("RGBA", (S, S), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.arc(box, a0, a1, fill=col + (al,), width=wd)
        tip = a1 if flip else a0; sgn = 1 if flip else -1      # 시계 방향이면 끝 쪽, 반시계면 시작 쪽에 화살촉
        ta = math.radians(tip); px, py = c + r4 * math.cos(ta), c + r4 * math.sin(ta)
        tx, ty = -math.sin(ta) * sgn, math.cos(ta) * sgn; nx, ny = math.cos(ta), math.sin(ta); h = S * 0.075
        od.polygon([(px + tx * h * 1.25, py + ty * h * 1.25), (px + nx * h, py + ny * h), (px - nx * h, py - ny * h)], fill=col + (al,))
        im.alpha_composite(ov)
    if u > 0.6:
        la = int(255 * ease((u - 0.6) / 0.4)); f = _f(S * 0.085); t = "LOW"; b = d.textbbox((0, 0), t, font=f); tw, th = b[2] - b[0], b[3] - b[1]
        pill = Image.new("RGBA", (S, S), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill); py0 = S * 0.60
        pd.rounded_rectangle((c - tw / 2 - S * 0.04, py0, c + tw / 2 + S * 0.04, py0 + th + S * 0.06), radius=S * 0.05, fill=TEAL + (la,))
        pd.text((c - tw / 2 - b[0], py0 + S * 0.03 - b[1]), t, font=f, fill=NAVY + (la,))
        im.alpha_composite(pill)
    return im

KINDS = {"thermostat": _thermostat, "fan": _fan, "heater": _heater}
_cache = {}
def icon(kind, u, size):
    key = (kind, round(u, 2), size)
    if key not in _cache:
        ic = KINDS[kind](size * 3, round(u, 2)).resize((size, size), Image.LANCZOS); pad = 80
        base = Image.new("RGBA", (size + pad * 2, size + pad * 2), (0, 0, 0, 0)); sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 255), (pad, pad + 18), ic.split()[3].point(lambda v: int(v * 0.45)))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26))); base.alpha_composite(ic, (pad, pad)); _cache[key] = base
    return _cache[key]

def popup(area, kind, t):
    """area: PIL 그림(그림 영역). t: 아이콘 시작 뒤 지난 시간(초). 범위 밖이면 그대로 돌려줌"""
    if t < 0 or t >= DUR: return area
    if t < OUT0: b, sc, al = ease(t / 0.22), 0.25 + 0.75 * _pop(t / 0.45), min(1.0, t / 0.08)
    else:
        o = ease((t - OUT0) / (DUR - OUT0)); b, sc, al = 1 - o, 1 - 0.2 * o, 1 - o
    mode = area.mode; out = area.convert("RGB").filter(ImageFilter.GaussianBlur(BLUR * b)) if b > 0.01 else area.convert("RGB")
    u = ease((t - CH0) / (CH1 - CH0)); size = int(area.width * ICON_FRAC)
    if t >= CH1: sc *= 1 + 0.06 * math.sin(math.pi * min(1.0, (t - CH1) / 0.25))      # 다 바뀐 순간 살짝 통
    ic = icon(kind, u, size); ic = ic.resize((max(2, round(ic.width * sc)), max(2, round(ic.height * sc))), Image.LANCZOS)
    if al < 1: ic.putalpha(ic.split()[3].point(lambda v: int(v * al)))
    out = out.convert("RGBA"); out.alpha_composite(ic, ((area.width - ic.width) // 2, (area.height - ic.height) // 2))
    return out.convert(mode)

def sfx(sr):
    """아이콘 한 번의 효과음(길이 DUR, float32, 최대 약 0.55)"""
    x = np.zeros(int(sr * DUR), np.float32)
    def add(t0, s): k = int(sr * t0); s = s[:len(x) - k]; x[k:k + len(s)] += s.astype(np.float32)
    tt = np.arange(int(sr * 0.16)) / sr; f = 300 + 620 * np.exp(-tt * 38); ph = 2 * np.pi * np.cumsum(f) / sr
    s = np.sin(ph) * np.exp(-tt * 30) * 0.55 + np.sin(ph * 2) * np.exp(-tt * 55) * 0.15; s[:20] *= np.linspace(0, 1, 20); add(0, s)
    for i in range(8):
        t1 = np.arange(int(sr * 0.035)) / sr; add(CH0 + (CH1 - CH0) * i / 8, np.sin(2 * np.pi * (1500 - 70 * i) * t1) * np.exp(-t1 * 120) * 0.22)
    t2 = np.arange(int(sr * 0.22)) / sr; add(CH1, (np.sin(2 * np.pi * 1320 * t2) + 0.5 * np.sin(2 * np.pi * 1980 * t2)) * np.exp(-t2 * 16) * 0.22)
    return x

if __name__ == "__main__":      # 확인용: 아이콘 3종의 처음/중간/끝 모습을 한 장으로
    S = 360; sheet = Image.new("RGB", (S * 3 + 40, S * 3 + 40), (120, 110, 100))
    for r, k in enumerate(KINDS):
        for c, u in enumerate((0.0, 0.5, 1.0)): sheet.paste(KINDS[k](S, u), (20 + c * S, 20 + r * S), KINDS[k](S, u))
    sheet.save(os.path.join(HERE, "_icons_check.jpg"), quality=90); print("ok")

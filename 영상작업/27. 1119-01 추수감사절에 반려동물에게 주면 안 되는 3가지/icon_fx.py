# 아이콘 연출 (1119-01 추수감사절 반려동물 음식) — STEP마다 서로 다른 방식(복붙 느낌 금지, 둥근 게이지 없음, 이전 편 연출 재사용 없음)
#  bone  : 가운데 팝업 + 배경 강하게 흐림. 큰 뼈가 뜨고 → "딱" 두 동강 나며 뾰족한 조각이 튐 → 빨간 "SHARP PIECES"
#  fat   : 배경 흐림 없음. 위에서 접시 카드가 내려옴: 껍질 위로 기름방울이 뚝뚝 → 빨간 금지 줄 + "TOO FATTY" → 흰 살코기 + 초록 "PLAIN + SKINLESS"
#  onion : 배경 약하게 흐림. 왼쪽에서 스터핑 그릇이 밀려 들어옴 → 돋보기가 지나가며 숨은 양파·마늘이 드러남 → 빨간 "TOXIC TO PETS"
#  효과음도 종류마다 다름(모두 직접 합성). 길이는 모두 DUR초.
# 쓰는 법: frame = popup(area_img, kind, t - T0) ; track += sfx(sr, kind) at T0
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
DUR, CH0, CH1, OUT0 = 2.2, 0.55, 1.25, 2.0
ORANGE, TEAL, NAVY, FACE, RED, GREEN, YELLOW = (255, 150, 40), (64, 205, 190), (28, 44, 58), (245, 247, 250), (232, 60, 52), (46, 170, 90), (255, 214, 0)
INK = (20, 24, 28)
IVORY, IVORY_D = (250, 240, 214), (206, 186, 150)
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
def _pill_at(out, text, size, fill, cx, cy, u, al=1.0):
    p = _scale(_pill(text, size, fill, (255, 255, 255)), 0.6 + 0.4 * _pop(u / 0.35))
    _paste(out, _alpha(p, min(1.0, u / 0.1) * al), cx - p.width / 2, cy - p.height / 2)

# ------------------------------------------------------------ 1) 부러지는 뼈
_cache = {}
def _bone(W0):
    """가로로 누운 뼈 한 개(글자 없음)"""
    if ("bone", W0) in _cache: return _cache[("bone", W0)]
    W = W0 * SS; Hh = int(W * 0.42); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cy = Hh / 2; r = Hh * 0.23; sh = Hh * 0.13; ow = max(4, W // 90)
    ends = [(r * 1.25, cy - r * 0.78), (r * 1.25, cy + r * 0.78), (W - r * 1.25, cy - r * 0.78), (W - r * 1.25, cy + r * 0.78)]
    for k in (1, 0):                                          # 테두리 먼저, 그 위에 속
        g = ow * k; col = INK if k else IVORY
        d.rounded_rectangle((r * 1.3 - g, cy - sh - g, W - r * 1.3 + g, cy + sh + g), radius=int(sh), fill=col + (255,))
        for (x, y) in ends: d.ellipse((x - r - g, y - r - g, x + r + g, y + r + g), fill=col + (255,))
    d.rounded_rectangle((r * 2.2, cy + sh * 0.25, W - r * 2.2, cy + sh * 0.7), radius=int(sh * 0.3), fill=IVORY_D + (255,))   # 아래쪽 그늘
    out = im.resize((W0, int(W0 * 0.42)), Image.LANCZOS); _cache[("bone", W0)] = out; return out
def _bone_halves(W0):
    """지그재그로 갈라진 왼쪽·오른쪽 반쪽"""
    if ("halves", W0) in _cache: return _cache[("halves", W0)]
    b = _bone(W0); w, h = b.size; mx = w / 2
    zig = [(mx - 14, 0), (mx + 16, h * 0.22), (mx - 18, h * 0.42), (mx + 20, h * 0.60), (mx - 12, h * 0.80), (mx + 10, h)]
    ml = Image.new("L", (w, h), 0); ImageDraw.Draw(ml).polygon([(0, 0)] + zig + [(0, h)], fill=255)
    mr = Image.new("L", (w, h), 0); ImageDraw.Draw(mr).polygon([(w, 0)] + zig + [(w, h)], fill=255)
    L = b.copy(); L.putalpha(Image.fromarray(np.minimum(np.asarray(b.split()[3]), np.asarray(ml))))
    R = b.copy(); R.putalpha(Image.fromarray(np.minimum(np.asarray(b.split()[3]), np.asarray(mr))))
    for half in (L, R):                                       # 부러진 면에 진한 선
        ImageDraw.Draw(half).line(zig, fill=INK + (255,), width=5)
        half.putalpha(Image.fromarray(np.minimum(np.asarray(half.split()[3]), np.asarray(ml if half is L else mr))))
    _cache[("halves", W0)] = (L, R); return L, R
_SHARDS = [(-0.9, -1.0, 34, 20), (0.5, -1.25, 28, -35), (1.0, -0.6, 40, 50), (-0.5, 0.9, 30, 75), (0.75, 1.0, 26, -60), (-1.1, 0.25, 24, 10), (0.15, -0.75, 22, 100)]
def _shard(d, cx, cy, s, rot):
    pts = []
    for (a, k) in ((0, 1.0), (140, 0.42), (220, 0.42)):
        an = math.radians(a + rot); pts.append((cx + s * k * math.cos(an), cy + s * k * math.sin(an)))
    d.polygon(pts, fill=IVORY + (255,), outline=INK + (255,)); d.line(pts + [pts[0]], fill=INK + (255,), width=3)

# ------------------------------------------------------------ 2) 접시 카드 (껍질 + 기름방울 → 금지 → 흰 살코기)
T_DROPS, T_FLAG, T_GOOD = (0.36, 0.56, 0.76), 1.02, 1.50
def _plate_card(W0, t):
    W = W0 * SS; Hh = int(W * 0.66); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    good, flag = t >= T_GOOD, T_FLAG <= t < T_GOOD
    edge = GREEN if good else RED if flag else INK
    d.rounded_rectangle((0, 0, W - 1, Hh - 1), radius=int(W * 0.07), fill=FACE + (255,), outline=edge + (255,), width=W // 70 if (good or flag) else W // 110)
    cx, cy = W / 2, Hh * 0.60; rx, ry = W * 0.36, Hh * 0.24
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(255, 255, 255, 255), outline=(150, 158, 170, 255), width=W // 130)       # 접시
    d.ellipse((cx - rx * 0.72, cy - ry * 0.66, cx + rx * 0.72, cy + ry * 0.66), outline=(214, 220, 228, 255), width=W // 200)
    rng = np.random.default_rng(5)
    if not good:                                              # 노릇한 껍질 조각 + 기름
        for k in range(7):
            px = cx + (rng.random() - 0.5) * rx * 1.0; py = cy - ry * 0.25 + (rng.random() - 0.5) * ry * 0.5
            w, h = W * (0.10 + 0.05 * rng.random()), Hh * (0.07 + 0.03 * rng.random())
            col = (200 + int(30 * rng.random()), 120 + int(40 * rng.random()), 40 + int(20 * rng.random()))
            d.ellipse((px - w, py - h, px + w, py + h), fill=col + (255,), outline=(120, 66, 20, 255), width=W // 220)
            d.arc((px - w * 0.6, py - h * 0.6, px + w * 0.6, py + h * 0.6), 200, 320, fill=(255, 214, 140, 255), width=W // 200)
        for i, td in enumerate(T_DROPS):                      # 떨어지는 기름방울(눈물 모양) → 접시 위에 번들번들한 웅덩이
            dx = cx + (i - 1) * rx * 0.42; u = (t - td) / 0.18
            if 0 <= u < 1:
                y = Hh * 0.06 + (cy - ry * 0.3 - Hh * 0.06) * (u * u); r = W * 0.028
                d.polygon([(dx, y - r * 2.2), (dx - r * 0.8, y - r * 0.3), (dx + r * 0.8, y - r * 0.3)], fill=(255, 196, 40, 255))
                d.ellipse((dx - r, y - r, dx + r, y + r), fill=(255, 196, 40, 255), outline=(170, 110, 0, 255), width=W // 260)
            elif u >= 1:
                k = min(1.0, (u - 1) / 0.8); pw, ph = W * 0.07 * (0.6 + 0.4 * k), Hh * 0.030 * (0.6 + 0.4 * k)
                y = cy + ry * 0.30
                d.ellipse((dx - pw, y - ph, dx + pw, y + ph), fill=(255, 206, 60, 255), outline=(170, 110, 0, 255), width=W // 260)
                d.ellipse((dx - pw * 0.5, y - ph * 0.5, dx - pw * 0.1, y - ph * 0.1), fill=(255, 244, 190, 255))
        if flag:                                              # 빨간 금지 줄
            d.line((cx - rx * 0.92, cy + ry * 0.95, cx + rx * 0.92, cy - ry * 1.25), fill=RED + (255,), width=W // 28)
    else:                                                     # 흰 살코기 조각 + 초록 체크
        for k in range(5):
            px = cx + (k - 2) * rx * 0.30 + (rng.random() - 0.5) * 10; py = cy - ry * 0.12 + (rng.random() - 0.5) * ry * 0.4
            w, h = W * 0.075, Hh * 0.06
            d.rounded_rectangle((px - w, py - h, px + w, py + h), radius=int(h * 0.6), fill=(250, 238, 222, 255), outline=(176, 150, 120, 255), width=W // 220)
            d.line((px - w * 0.5, py, px + w * 0.5, py), fill=(226, 206, 184, 255), width=W // 260)
        r = W * 0.075; gx, gy = W * 0.86, Hh * 0.20
        d.ellipse((gx - r, gy - r, gx + r, gy + r), fill=GREEN + (255,), outline=(255, 255, 255, 255), width=W // 160)
        d.line([(gx - r * 0.48, gy + r * 0.02), (gx - r * 0.12, gy + r * 0.38), (gx + r * 0.5, gy - r * 0.34)], fill=(255, 255, 255, 255), width=int(r * 0.26), joint="curve")
    return im.resize((W0, int(W0 * 0.66)), Image.LANCZOS)

# ------------------------------------------------------------ 3) 스터핑 그릇 + 돋보기
T_LENS0, T_LENS1 = 0.45, 1.20
def _dish(W0, reveal):
    key = ("dish", W0, reveal)
    if key in _cache: return _cache[key]
    W = W0 * SS; Hh = int(W * 0.56); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ow = max(4, W // 110)
    d.ellipse((W * 0.09, Hh * 0.03, W * 0.91, Hh * 0.92), fill=(212, 158, 84, 255), outline=INK + (255,), width=ow)              # 스터핑 더미
    rng = np.random.default_rng(19)
    for _ in range(70):
        a, rr = rng.random() * math.pi, math.sqrt(rng.random())
        px = W / 2 + math.cos(a) * rr * W * 0.36; py = Hh * 0.50 - math.sin(a) * rr * Hh * 0.40
        w, h = W * (0.022 + 0.02 * rng.random()), Hh * (0.03 + 0.025 * rng.random())
        g = rng.random(); col = (60, 130, 70) if g > 0.9 else (190 + int(45 * g), 130 + int(50 * g), 60 + int(40 * g))
        d.rounded_rectangle((px - w, py - h, px + w, py + h), radius=int(min(w, h) * 0.5), fill=col + (255,))
    if reveal:                                                # 숨어 있던 양파·마늘
        ox, oy, r = W * 0.33, Hh * 0.30, Hh * 0.17
        d.ellipse((ox - r * 1.14, oy - r * 1.14, ox + r * 1.14, oy + r * 1.14), fill=(255, 255, 255, 255))
        d.ellipse((ox - r, oy - r, ox + r, oy + r), fill=(150, 66, 132, 255), outline=INK + (255,), width=ow)
        for k in (0.76, 0.52, 0.28):
            d.ellipse((ox - r * k, oy - r * k, ox + r * k, oy + r * k), fill=(246, 228, 240, 255) if k != 0.52 else (214, 170, 204, 255), outline=(150, 66, 132, 255), width=max(2, ow // 2))
        gx, gy, r = W * 0.66, Hh * 0.32, Hh * 0.16
        bulb = [(gx, gy - r * 1.45), (gx + r * 0.35, gy - r * 0.8), (gx + r * 1.05, gy - r * 0.1), (gx + r * 0.95, gy + r * 0.7), (gx, gy + r),
                (gx - r * 0.95, gy + r * 0.7), (gx - r * 1.05, gy - r * 0.1), (gx - r * 0.35, gy - r * 0.8)]
        big = [(gx + (x - gx) * 1.16, gy + (y - gy) * 1.14) for x, y in bulb]
        d.polygon(big, fill=(255, 255, 255, 255))
        d.polygon(bulb, fill=(250, 246, 236, 255)); d.line(bulb + [bulb[0]], fill=INK + (255,), width=ow, joint="curve")
        for sx in (-0.38, 0.0, 0.38):
            d.arc((gx + r * (sx - 0.5), gy - r * 0.9, gx + r * (sx + 0.5), gy + r * 1.0), 60 if sx < 0 else 80, 120 if sx > 0 else 100, fill=(186, 170, 150, 255), width=max(2, ow // 2))
            d.line((gx + r * sx * 0.9, gy - r * 0.55, gx + r * sx * 1.1, gy + r * 0.75), fill=(196, 180, 160, 255), width=max(2, ow // 2))
    d.rounded_rectangle((W * 0.0, Hh * 0.56, W * 0.10, Hh * 0.70), radius=int(Hh * 0.05), fill=FACE + (255,), outline=INK + (255,), width=ow)   # 손잡이
    d.rounded_rectangle((W * 0.90, Hh * 0.56, W - 1, Hh * 0.70), radius=int(Hh * 0.05), fill=FACE + (255,), outline=INK + (255,), width=ow)
    d.rounded_rectangle((W * 0.06, Hh * 0.50, W * 0.94, Hh * 0.98), radius=int(Hh * 0.14), fill=FACE + (255,), outline=INK + (255,), width=ow)  # 그릇
    d.rounded_rectangle((W * 0.12, Hh * 0.62, W * 0.88, Hh * 0.68), radius=int(Hh * 0.03), fill=(214, 222, 232, 255))
    out = im.resize((W0, int(W0 * 0.56)), Image.LANCZOS); _cache[key] = out; return out
def _lens_ring(R):
    key = ("lens", R)
    if key in _cache: return _cache[key]
    S = int(R * 3.4) * SS; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = R * 1.2 * SS; r = R * SS
    an = math.radians(45); hx0, hy0 = c + r * math.cos(an), c + r * math.sin(an); hx1, hy1 = c + r * 2.0 * math.cos(an), c + r * 2.0 * math.sin(an)
    d.line((hx0, hy0, hx1, hy1), fill=INK + (255,), width=int(r * 0.34)); d.line((hx0, hy0, hx1, hy1), fill=ORANGE + (255,), width=int(r * 0.20))
    d.ellipse((c - r, c - r, c + r, c + r), fill=(190, 240, 236, 46), outline=INK + (255,), width=int(r * 0.17))
    d.ellipse((c - r * 0.93, c - r * 0.93, c + r * 0.93, c + r * 0.93), outline=(255, 255, 255, 255), width=int(r * 0.05))
    d.arc((c - r * 0.7, c - r * 0.7, c + r * 0.7, c + r * 0.7), 200, 250, fill=(255, 255, 255, 220), width=int(r * 0.07))
    out = im.resize((S // SS, S // SS), Image.LANCZOS); _cache[key] = out; return out

# ------------------------------------------------------------ 화면에 얹기
def popup(area, kind, t):
    """area: PIL 그림(그림 영역). t: 연출 시작 뒤 지난 시간(초). 범위 밖이면 그대로 돌려줌"""
    if t < 0 or t >= DUR: return area
    mode = area.mode; W, H = area.size
    o = ease((t - OUT0) / (DUR - OUT0)) if t >= OUT0 else 0.0
    if kind == "bone":
        b = ease(t / 0.22) * (1 - o)
        out = (area.convert("RGB").filter(ImageFilter.GaussianBlur(22 * b)) if b > 0.01 else area.convert("RGB")).convert("RGBA")
        bw = int(W * 0.70); cy = H // 2 - 130; al = min(1.0, t / 0.08) * (1 - o); sc = (0.25 + 0.75 * _pop(t / 0.45)) * (1 - 0.2 * o)
        if t < CH0:                                           # 통뼈(부러지기 직전에 살짝 떨림)
            bone = _scale(_bone(bw), sc); dx = 0
            if t > CH0 - 0.16: dx = 7 * math.sin((t - (CH0 - 0.16)) * 120)
            _paste(out, _alpha(bone, al), (W - bone.width) / 2 + dx, cy - bone.height / 2)
        else:                                                 # 딱! 두 동강 + 조각
            u = t - CH0; k = 1 - math.exp(-9 * u); L, R = _bone_halves(bw)
            for half, sgn in ((L, -1), (R, 1)):
                rot = half.rotate(-sgn * 15 * k, resample=Image.BICUBIC, center=(bw / 2 - sgn * bw * 0.30, half.height / 2))
                _paste(out, _alpha(rot, al), (W - bw) / 2 + sgn * 26 * k, cy - half.height / 2 + 30 * k)
            lay = Image.new("RGBA", out.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            kk = 1 - math.exp(-5 * u)
            for (vx, vy, s, r0) in _SHARDS:
                _shard(d, W / 2 + vx * 170 * kk, cy + vy * 150 * kk + 90 * u * u, s, r0 + 260 * u)
            if u < 0.14:                                      # 터지는 순간 흰 줄
                for j in range(8):
                    an = math.radians(j * 45 + 12); r0, r1 = 40 + 260 * u / 0.14, 90 + 330 * u / 0.14
                    d.line((W / 2 + r0 * math.cos(an), cy + r0 * math.sin(an), W / 2 + r1 * math.cos(an), cy + r1 * math.sin(an)), fill=(255, 255, 255, 230), width=9)
            _paste(out, _alpha(lay, al), 0, 0)
        if t >= CH1:
            _pill_at(out, "SHARP PIECES", 62, RED, W / 2, cy + 300, t - CH1, 1 - o)
        return out.convert(mode)
    if kind == "fat":                                         # 흐림 없음, 위에서 내려오는 접시 카드(왼쪽 위 — 루미 얼굴을 가리지 않음)
        out = area.convert("RGBA"); cw = int(W * 0.54); card = _plate_card(cw, t)
        yf = 150; x = int(W * 0.05); y = yf - (yf + card.height) * (1 - _pop(t / 0.42)) - (yf + card.height + 40) * o
        if 0 <= t - T_FLAG < 0.25: x += 12 * (1 - (t - T_FLAG) / 0.25) * math.sin((t - T_FLAG) * 80)
        if 0 <= t - T_GOOD < 0.2: card = _scale(card, 1 + 0.05 * (1 - (t - T_GOOD) / 0.2))
        sh = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((30, 30, card.width + 30, card.height + 30), radius=int(cw * 0.07), fill=(0, 0, 0, 130)); sh = sh.filter(ImageFilter.GaussianBlur(14))
        _paste(out, sh, x - 22, y - 16); _paste(out, card, x, y)
        py = y + card.height + 58
        if T_FLAG <= t < T_GOOD: _pill_at(out, "TOO FATTY", 54, RED, x + cw / 2, py, t - T_FLAG)
        elif t >= T_GOOD: _pill_at(out, "PLAIN + SKINLESS", 50, GREEN, x + cw / 2 + 20, py, t - T_GOOD)
        return out.convert(mode)
    # onion: 왼쪽에서 밀려 들어오는 스터핑 그릇 + 돋보기
    b = ease(t / 0.22) * (1 - o)
    out = (area.convert("RGB").filter(ImageFilter.GaussianBlur(8 * b)) if b > 0.01 else area.convert("RGB")).convert("RGBA")
    dw = int(W * 0.62); plain, rev = _dish(dw, False), _dish(dw, True)
    xf = int(W * 0.05); x = xf - (xf + dw) * (1 - _pop(t / 0.42)) - (xf + dw + 40) * o; y = 190
    R = int(dw * 0.19)
    if t < T_LENS0: lx, ly = dw * 0.05, plain.height * 0.95
    elif t < T_LENS1:
        u = ease((t - T_LENS0) / (T_LENS1 - T_LENS0)); lx = dw * (0.14 + 0.66 * u); ly = plain.height * (0.34 - 0.05 * math.sin(u * math.pi))
    else:
        u = ease((t - T_LENS1) / 0.3); lx = dw * (0.80 + 0.12 * u); ly = plain.height * (0.34 + 0.50 * u)
    full = ease((t - T_LENS1) / 0.18)                         # 돋보기가 지나간 뒤에는 전체가 드러난 채로 남음
    dish = plain.copy()
    if t >= T_LENS0:
        m = Image.new("L", plain.size, 0); md = ImageDraw.Draw(m)
        md.rectangle((0, 0, lx, plain.height), fill=int(255 * 1.0))                                  # 지나간 자리(왼쪽)는 드러남
        md.ellipse((lx - R, ly - R, lx + R, ly + R), fill=255)
        if full > 0: m = Image.blend(m, Image.new("L", plain.size, 255), full)
        dish = Image.composite(rev, plain, m)
    sh = Image.new("RGBA", (dw + 60, plain.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, int(plain.height * 0.5) + 30, dw + 30, plain.height + 30), radius=30, fill=(0, 0, 0, 120)); sh = sh.filter(ImageFilter.GaussianBlur(14))
    _paste(out, sh, x - 22, y - 14); _paste(out, dish, x, y)
    ring = _lens_ring(R); _paste(out, ring, x + lx - R * 1.2, y + ly - R * 1.2)
    if t >= CH1:
        _pill_at(out, "TOXIC TO PETS", 56, RED, x + dw / 2, y + plain.height + 64, t - CH1, 1 - o)
    return out.convert(mode)

def sfx(sr, kind="bone"):
    """연출 한 번의 효과음(길이 DUR, float32). 종류마다 다른 소리"""
    x = np.zeros(int(sr * DUR), np.float32); rng = np.random.default_rng(19)
    def add(t0, s):
        k = int(sr * t0); s = s[:len(x) - k]; x[k:k + len(s)] += s.astype(np.float32)
    def tone(f, dur, dec, amp=0.22): t = np.arange(int(sr * dur)) / sr; return np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * amp
    def swish(dur, amp=0.08): t = np.arange(int(sr * dur)) / sr; return rng.standard_normal(len(t)) * np.sin(np.pi * t / dur) ** 2 * amp
    def thud(f0, amp=0.5): t = np.arange(int(sr * 0.32)) / sr; return np.sin(2 * np.pi * (f0 * t - f0 * 0.5 * t ** 2)) * np.exp(-t * 13) * amp + rng.standard_normal(len(t)) * np.exp(-t * 150) * 0.12
    if kind == "bone":
        add(0.0, tone(520, 0.12, 26, 0.2)); add(0.05, tone(780, 0.14, 22, 0.16))                    # 뜨는 "팝"
        t = np.arange(int(sr * 0.09)) / sr                                                           # "딱!" (짧고 마른 소리 두 겹)
        crack = rng.standard_normal(len(t)) * np.exp(-t * 90) * 0.55 + np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 120) * 0.25
        add(CH0, crack); add(CH0 + 0.035, crack * 0.5)
        for k in range(4): add(CH0 + 0.10 + 0.06 * k, tone(2600 + 500 * k, 0.04, 90, 0.07))        # 조각 튀는 "틱틱"
        add(CH1, thud(130))                                                                          # 경고 "쿵"
    elif kind == "fat":
        add(0.0, swish(0.26))                                                                        # 내려오는 스윽
        for td in T_DROPS:                                                                           # 기름방울 "뚝"
            t = np.arange(int(sr * 0.10)) / sr; f = 950 - 5200 * t
            add(td + 0.17, np.sin(2 * np.pi * np.cumsum(np.maximum(f, 200)) / sr) * np.exp(-t * 34) * 0.24)
        t = np.arange(int(sr * 0.22)) / sr                                                           # 금지 "삐빅"
        add(T_FLAG, np.sign(np.sin(2 * np.pi * 185 * t)) * 0.10 * (np.sin(2 * np.pi * 4.5 * t) > 0) * np.exp(-t * 3))
        add(T_GOOD, tone(1319, 0.28, 12, 0.2)); add(T_GOOD + 0.09, tone(1760, 0.34, 10, 0.2))        # 괜찮은 쪽 "띠링"
    else:
        add(0.0, swish(0.3, 0.07))                                                                   # 밀려 들어오는 스윽
        add(T_LENS0 + 0.22, tone(1245, 0.12, 26, 0.18)); add(T_LENS0 + 0.50, tone(1568, 0.12, 26, 0.18))   # 양파·마늘 발견 "뾱 뾱"
        t = np.arange(int(sr * 0.45)) / sr                                                           # 독성 경고 낮은 "둥—"
        add(CH1, (np.sin(2 * np.pi * 98 * t) + 0.5 * np.sin(2 * np.pi * 104 * t)) * np.minimum(1, t / 0.01) * np.exp(-t * 7) * 0.34)
        add(CH1, rng.standard_normal(int(sr * 0.05)) * np.exp(-np.arange(int(sr * 0.05)) / sr * 120) * 0.12)
    return x

KINDS = ("bone", "fat", "onion")
if __name__ == "__main__":      # 확인용: 연출 3종을 시간별로 한 장에
    bg = Image.new("RGB", (1080, 1090), (150, 132, 112)); ImageDraw.Draw(bg).rectangle((0, 640, 1080, 1090), fill=(120, 96, 70))
    ts = [0.15, 0.45, 0.62, 0.9, 1.15, 1.4, 1.7, 2.1]; sheet = Image.new("RGB", (360 * len(ts), 363 * 3))
    for r, k in enumerate(KINDS):
        for c, t in enumerate(ts): sheet.paste(popup(bg, k, t).resize((360, 363)), (c * 360, r * 363))
    sheet.save(os.path.join(HERE, "_icons_check.jpg"), quality=88); print("ok", [float(np.abs(sfx(24000, k)).max()) for k in KINDS])

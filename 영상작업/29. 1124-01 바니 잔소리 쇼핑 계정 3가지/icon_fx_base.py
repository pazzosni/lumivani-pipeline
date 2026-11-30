# 아이콘 연출 (1120-01 가짜 블랙프라이데이 할인) — STEP마다 서로 다른 방식(복붙 느낌 금지, 둥근 게이지 없음, 이전 편 연출 재사용 없음)
#  price : 가운데 + 배경 강하게 흐림. 가격판 숫자가 드르륵 굴러 $299 → $9 → 덜컹 흔들리며 빨간 "TOO CHEAP"
#  tiles : 배경 흐림 없음. 글자 타일 S H O P M A R T(지어낸 이름)가 하나씩 떨어짐 → 'O' 타일이 뒤집혀 빨간 '0' + 동그라미 → "FAKE SPELLING"
#  stamp : 배경 약하게 흐림. 왼쪽 위에 빨간 느낌표 불만 카드 4장이 촤라락 펼쳐짐 → 도장 쾅 "DON'T PAY"
#  효과음도 종류마다 다름(모두 직접 합성). 길이는 모두 DUR초.
# 쓰는 법: frame = popup(area_img, kind, t - T0) ; track += sfx(sr, kind) at T0
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
if not os.path.exists(FONT): FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
DUR, CH0, CH1, OUT0 = 2.2, 0.55, 1.25, 2.0
NAVY, FACE, RED, GREEN, YELLOW = (28, 44, 58), (245, 247, 250), (232, 60, 52), (46, 170, 90), (255, 214, 0)
INK = (20, 24, 28)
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
def _pill(text, size, fill, fg):
    f = _f(size * SS); tw = f.getlength(text); bw, bh = int(tw + size * SS * 1.1), int(size * SS * 1.7)
    im = Image.new("RGBA", (bw + 12 * SS, bh + 12 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3 * SS, 3 * SS, bw + 9 * SS, bh + 9 * SS), radius=bh // 2, fill=fill + (255,), outline=(0, 0, 0, 255), width=3 * SS)
    _ctext(d, im.width / 2, im.height / 2, text, f, fg + (255,))
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
def _pill_at(out, text, size, fill, cx, cy, u, al=1.0):
    p = _scale(_pill(text, size, fill, (255, 255, 255)), 0.6 + 0.4 * _pop(u / 0.35))
    _paste(out, _alpha(p, min(1.0, u / 0.1) * al), cx - p.width / 2, cy - p.height / 2)
def _shadow(out, x, y, w, h, r=30, a=130):
    sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 30, w + 30, h + 30), radius=r, fill=(0, 0, 0, a)); _paste(out, sh.filter(ImageFilter.GaussianBlur(14)), x - 22, y - 16)

# ------------------------------------------------------------ 1) 굴러 떨어지는 가격판
T_ROLL0, T_ROLL1 = 0.30, 1.10
def _price_board(W0, t):
    W = W0 * SS; Hh = int(W * 0.46); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ow = max(4, W // 90)
    d.rounded_rectangle((ow, ow, W - ow, Hh - ow), radius=int(Hh * 0.16), fill=NAVY + (255,), outline=INK + (255,), width=ow)
    d.rounded_rectangle((W * 0.05, Hh * 0.13, W * 0.95, Hh * 0.87), radius=int(Hh * 0.10), fill=FACE + (255,))
    u = (t - T_ROLL0) / (T_ROLL1 - T_ROLL0); v = 299 - 290 * ease(u); n = int(round(v))
    rolling = 0 < u < 1
    f = _f(Hh * 0.56); col = RED if u >= 1 else INK
    txt = f"${n}"
    if rolling:                                               # 구르는 동안: 숫자가 위에서 내려오는 듯 두 겹으로
        fr = (v % 1.0); off = Hh * 0.5 * fr
        clip = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); cd = ImageDraw.Draw(clip)
        _ctext(cd, W / 2, Hh / 2 - off, txt, f, INK + (255,)); _ctext(cd, W / 2, Hh / 2 - off + Hh * 0.5, f"${max(n - 1, 9)}", f, INK + (120,))
        m = Image.new("L", (W, Hh), 0); ImageDraw.Draw(m).rounded_rectangle((W * 0.05, Hh * 0.13, W * 0.95, Hh * 0.87), radius=int(Hh * 0.10), fill=255)
        im.paste(clip, (0, 0), Image.composite(clip.split()[3], Image.new("L", (W, Hh), 0), m))
    else:
        _ctext(d, W / 2, Hh / 2, txt, f, col + (255,))
    return im.resize((W0, int(W0 * 0.46)), Image.LANCZOS)

# ------------------------------------------------------------ 2) 글자 타일
WORD, FLIP_I, T_FLIP, T_RING, T_TAG = "SHOPMART", 2, 0.95, 1.15, 1.38
_cache = {}
def _tile(s, ch, bad):
    key = (s, ch, bad)
    if key in _cache: return _cache[key]
    S = s * SS; im = Image.new("RGBA", (S, int(S * 1.18)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ow = max(4, S // 16)
    d.rounded_rectangle((ow // 2, ow // 2, S - ow // 2, S * 1.18 - ow // 2), radius=int(S * 0.2), fill=(RED if bad else FACE) + (255,), outline=INK + (255,), width=ow)
    _ctext(d, S / 2, S * 0.59, ch, _f(S * 0.74), ((255, 255, 255) if bad else INK) + (255,))
    out = im.resize((s, int(s * 1.18)), Image.LANCZOS); _cache[key] = out; return out

# ------------------------------------------------------------ 3) 불만 카드 + 도장
_ANG = (-33, -11, 11, 33)
def _card(w):
    if ("card", w) in _cache: return _cache[("card", w)]
    W = w * SS; Hh = int(W * 1.35); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ow = max(4, W // 40)
    d.rounded_rectangle((ow, ow, W - ow, Hh - ow), radius=int(W * 0.12), fill=FACE + (255,), outline=INK + (255,), width=ow)
    r = W * 0.2; cx, cy = W / 2, Hh * 0.27
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (255,)); _ctext(d, cx, cy, "!", _f(r * 1.5), (255, 255, 255, 255))
    for k, wd in enumerate((0.7, 0.55, 0.64)):
        y = Hh * (0.52 + 0.13 * k); d.rounded_rectangle((W * 0.15, y, W * (0.15 + wd), y + Hh * 0.05), radius=int(Hh * 0.025), fill=(190, 198, 208, 255))
    out = im.resize((w, int(w * 1.35)), Image.LANCZOS); _cache[("card", w)] = out; return out
def _stamp(w):
    if ("stamp", w) in _cache: return _cache[("stamp", w)]
    W = w * SS; Hh = int(W * 0.36); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ow = int(Hh * 0.09)
    d.rounded_rectangle((ow, ow, W - ow, Hh - ow), radius=int(Hh * 0.2), fill=(255, 255, 255, 235), outline=RED + (255,), width=ow)
    _ctext(d, W / 2, Hh / 2, "DON'T PAY", _f(Hh * 0.52), RED + (255,))
    out = im.resize((w, int(w * 0.36)), Image.LANCZOS).rotate(11, resample=Image.BICUBIC, expand=True); _cache[("stamp", w)] = out; return out

# ------------------------------------------------------------ 화면에 얹기
def popup(area, kind, t):
    """area: PIL 그림(그림 영역). t: 연출 시작 뒤 지난 시간(초). 범위 밖이면 그대로 돌려줌"""
    if t < 0 or t >= DUR: return area
    mode = area.mode; W, H = area.size
    o = ease((t - OUT0) / (DUR - OUT0)) if t >= OUT0 else 0.0
    if kind == "price":
        b = ease(t / 0.22) * (1 - o)
        out = (area.convert("RGB").filter(ImageFilter.GaussianBlur(22 * b)) if b > 0.01 else area.convert("RGB")).convert("RGBA")
        bw = int(W * 0.66); cy = H // 2 - 120; sc = (0.25 + 0.75 * _pop(t / 0.4)) * (1 - 0.2 * o); al = min(1.0, t / 0.08) * (1 - o)
        board = _scale(_price_board(bw, t), sc); dx = dy = 0
        if T_ROLL0 < t < T_ROLL1: dy = 3 * math.sin(t * 70)
        if 0 <= t - CH1 < 0.3: k = 1 - (t - CH1) / 0.3; dx = 16 * k * math.sin((t - CH1) * 75)
        x, y = (W - board.width) / 2 + dx, cy - board.height / 2 + dy
        if al >= 1: _shadow(out, int(x), int(y), board.width, board.height)
        _paste(out, _alpha(board, al), x, y)
        if t >= CH1: _pill_at(out, "TOO CHEAP", 64, RED, W / 2, cy + 250, t - CH1, 1 - o)
        return out.convert(mode)
    if kind == "tiles":                                       # 흐림 없음, 위쪽에 한 줄
        out = area.convert("RGBA"); s = int(W * 0.104); gap = int(s * 0.10); n = len(WORD)
        x0 = (W - (n * s + (n - 1) * gap)) / 2; yf = 235
        for i, ch in enumerate(WORD):
            ti = t - 0.07 * i
            if ti < 0: continue
            y = yf - (yf + s * 1.3) * (1 - _pop(ti / 0.34)) - (yf + s * 1.4) * o
            x = x0 + i * (s + gap); bad = False; kx = 1.0
            if i == FLIP_I and t >= T_FLIP:
                uf = (t - T_FLIP) / 0.24; bad = uf >= 0.5; kx = max(0.06, abs(math.cos(math.pi * min(uf, 1.0))))
                ch = "0" if bad else ch
            tl = _tile(s, ch, bad)
            if kx < 0.999: tl = tl.resize((max(2, int(s * kx)), tl.height), Image.LANCZOS)
            if i == FLIP_I and t >= T_FLIP + 0.12: tl = _scale(tl, 1 + 0.22 * ease((t - T_FLIP - 0.12) / 0.15)); 
            _paste(out, tl, x + (s - tl.width) / 2, y - (tl.height - s * 1.18) / 2)
        if t >= T_RING:                                       # 바뀐 타일에 빨간 동그라미
            u = ease((t - T_RING) / 0.22); lay = Image.new("RGBA", out.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            cx = x0 + FLIP_I * (s + gap) + s / 2; cy = yf + s * 0.59 - (yf + s * 1.4) * o; r = s * 0.95
            d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * u, fill=(0, 0, 0, 255), width=20); d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * u, fill=RED + (255,), width=12)
            _paste(out, _alpha(lay, 1 - o), 0, 0)
        if t >= T_TAG: _pill_at(out, "FAKE SPELLING", 54, RED, W / 2, yf + s * 1.18 + 110, t - T_TAG, 1 - o)
        return out.convert(mode)
    # stamp: 왼쪽 위에 펼쳐지는 불만 카드 + 도장
    b = ease(t / 0.22) * (1 - o)
    out = (area.convert("RGB").filter(ImageFilter.GaussianBlur(8 * b)) if b > 0.01 else area.convert("RGB")).convert("RGBA")
    cw = int(W * 0.21); card = _card(cw); px, py = W * 0.29, 700 + 500 * o      # 부채꼴의 중심(카드 아래쪽)
    al = min(1.0, t / 0.1) * (1 - o)
    for i, a in enumerate(_ANG):
        u = _pop((t - 0.05 - 0.09 * i) / 0.4) if t > 0.05 + 0.09 * i else 0.0
        ang = a * u; big = Image.new("RGBA", (cw * 5, card.height * 2 + 360), (0, 0, 0, 0))
        big.alpha_composite(card, (big.width // 2 - cw // 2, 0))
        rot = big.rotate(-ang, resample=Image.BICUBIC, center=(big.width / 2, big.height / 2))
        _paste(out, _alpha(rot, al), px - big.width / 2, py - big.height / 2)
    if t >= CH1:
        u = (t - CH1) / 0.13; st = _stamp(int(W * 0.40)); st = _scale(st, 1 + 1.3 * (1 - ease(u)))
        _paste(out, _alpha(st, min(1.0, u * 1.5) * (1 - o)), px - st.width / 2, py - card.height * 0.5 - 150 - st.height / 2)
    return out.convert(mode)

def sfx(sr, kind="price"):
    """연출 한 번의 효과음(길이 DUR, float32). 종류마다 다른 소리"""
    x = np.zeros(int(sr * DUR), np.float32); rng = np.random.default_rng(20)
    def add(t0, s):
        k = int(sr * t0); s = s[:len(x) - k]; x[k:k + len(s)] += s.astype(np.float32)
    def tone(f, dur, dec, amp=0.22): t = np.arange(int(sr * dur)) / sr; return np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * amp
    def swish(dur, amp=0.08): t = np.arange(int(sr * dur)) / sr; return rng.standard_normal(len(t)) * np.sin(np.pi * t / dur) ** 2 * amp
    def thud(f0, amp=0.5): t = np.arange(int(sr * 0.32)) / sr; return np.sin(2 * np.pi * (f0 * t - f0 * 0.5 * t ** 2)) * np.exp(-t * 13) * amp + rng.standard_normal(len(t)) * np.exp(-t * 150) * 0.12
    def click(amp=0.3): t = np.arange(int(sr * 0.03)) / sr; return rng.standard_normal(len(t)) * np.exp(-t * 260) * amp
    if kind == "price":
        add(0.0, tone(440, 0.12, 26, 0.2))                                                           # 뜨는 "팝"
        for k in range(16):                                                                          # 드르륵(점점 낮아지고 느려짐)
            u = k / 15; add(T_ROLL0 + (T_ROLL1 - T_ROLL0) * u ** 1.5, tone(1900 - 1100 * u, 0.035, 110, 0.13) + click(0.12)[:int(sr * 0.03)].sum() * 0)
            add(T_ROLL0 + (T_ROLL1 - T_ROLL0) * u ** 1.5, click(0.14))
        add(CH1, thud(110, 0.55)); add(CH1 + 0.02, click(0.3))                                       # 덜컹
    elif kind == "tiles":
        for i in range(len(WORD)): add(0.07 * i + 0.13, click(0.26)); add(0.07 * i + 0.13, tone(900 + 60 * i, 0.05, 70, 0.1))   # 타일 딸깍
        add(T_FLIP, swish(0.22, 0.10))                                                               # 뒤집힘
        t = np.arange(int(sr * 0.26)) / sr                                                           # 틀림 "삐—"
        add(T_FLIP + 0.14, np.sign(np.sin(2 * np.pi * 160 * t)) * 0.10 * np.exp(-t * 6))
        add(T_TAG, tone(330, 0.2, 14, 0.2))
    else:
        for i in range(4): add(0.05 + 0.09 * i, swish(0.11, 0.13)); add(0.10 + 0.09 * i, click(0.16))   # 카드 촤라락
        add(CH1 + 0.10, thud(85, 0.7)); add(CH1 + 0.10, click(0.4))                                  # 도장 쾅
    return x

KINDS = ("price", "tiles", "stamp")
if __name__ == "__main__":      # 확인용: 연출 3종을 시간별로 한 장에
    bg = Image.new("RGB", (1080, 1090), (150, 132, 112)); ImageDraw.Draw(bg).rectangle((0, 640, 1080, 1090), fill=(120, 96, 70))
    ts = [0.15, 0.45, 0.7, 0.95, 1.1, 1.3, 1.6, 2.1]; sheet = Image.new("RGB", (360 * len(ts), 363 * 3))
    for r, k in enumerate(KINDS):
        for c, t in enumerate(ts): sheet.paste(popup(bg, k, t).resize((360, 363)), (c * 360, r * 363))
    sheet.save(os.path.join(HERE, "_icons_check.jpg"), quality=88); print("ok", [float(np.abs(sfx(24000, k)).max()) for k in KINDS])

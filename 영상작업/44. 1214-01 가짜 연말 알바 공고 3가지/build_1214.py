# -*- coding: utf-8 -*-
# build_1214.py — 1214-01 「가짜 연말 알바 공고 3가지」 첫 실사판 조립 (2026-12-14)
# 클립 6개를 이어 붙인 base.mp4 위에: 작은 연출(구석 카드·배지·도장·자물쇠·말풍선)만 얹음 — 화면 흐림·모자이크 팝업 없음
# 루미·바니 대사(Kokoro) + 아래쪽 작은 대사 자막(말하는 캐릭터 색 이름표) + BGM 4번 owies-ukulele(대사보다 18dB 아래) + 클립 자체 소리(살짝)
import json, math, os, subprocess, sys
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("SRC", "/mnt/user-data/uploads/LUMIVANI/영상작업")
FX = os.path.join(SRC, "fonts", "Inter-ExtraBold.otf"); FB = os.path.join(SRC, "fonts", "Inter-Bold.otf")
BGM = os.path.join(SRC, "mixkit-owies-ukulele-1072.mp3")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "1214-01_final.mp4")
TEAL, MUST, RED, GREEN, INK = (40, 170, 160), (226, 172, 40), (226, 58, 50), (46, 170, 90), (22, 24, 28)
SS = 2

def F(s, p=FX): return ImageFont.truetype(p, int(s))
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def pop(u): u = max(0.0, min(1.0, u)); return 1 - math.exp(-7 * u) * math.cos(11 * u)
def alpha(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0.0, a)))); return im
def scale(im, k): return im.resize((max(2, round(im.width * k)), max(2, round(im.height * k))), Image.LANCZOS)
def paste_c(out, im, cx, cy):
    x, y = int(round(cx - im.width / 2)), int(round(cy - im.height / 2))
    x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, W - x), min(im.height, H - y)
    if x1 > x0 and y1 > y0: out.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))
def fade(t, t0, t1, fi=0.18, fo=0.25): return min(ease((t - t0) / fi), ease((t1 - t) / fo)) if t0 <= t <= t1 else 0.0
def shadowed(im, r=10, a=120):
    from PIL import ImageFilter
    pad = r * 3; sh = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    m = im.getchannel("A").point(lambda v: int(v * a / 255)); blk = Image.new("RGBA", im.size, (0, 0, 0, 255)); blk.putalpha(m)
    sh.alpha_composite(blk, (pad, pad + r // 2)); sh = sh.filter(ImageFilter.GaussianBlur(r)); sh.alpha_composite(im, (pad, pad)); return sh

# ---------------------------------------------------------------- 그림 재료(한 번만 그림)
def pill(text, size, bg, fg=(255, 255, 255), outline=None, font=FX, padx=0.62):
    f = F(size * SS, font); tw = f.getlength(text); h = int(size * SS * 1.65); w = int(tw + size * SS * padx * 2)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg, outline=outline, width=3 * SS if outline else 0)
    b = d.textbbox((0, 0), text, font=f); d.text(((w - (b[0] + b[2])) / 2, (h - (b[1] + b[3])) / 2), text, font=f, fill=fg)
    return im.resize((w // SS, h // SS), Image.LANCZOS)

def check_icon(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    d.line([(cx - r * .45, cy + r * .02), (cx - r * .1, cy + r * .36), (cx + r * .5, cy - r * .36)], fill="white", width=max(3, int(r * .26)), joint="curve")
def x_icon(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col); k = r * .42; w = max(3, int(r * .26))
    d.line([(cx - k, cy - k), (cx + k, cy + k)], fill="white", width=w); d.line([(cx - k, cy + k), (cx + k, cy - k)], fill="white", width=w)

def card(w, h, dark=True):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if dark: d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=26 * SS, fill=(18, 20, 26, 222), outline=(255, 255, 255, 70), width=2 * SS)
    else: d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=26 * SS, fill=(250, 250, 252, 245), outline=(210, 214, 222, 255), width=2 * SS)
    return im, d

def url_row(text, good):                     # 주소 한 줄(✓ 초록 / ✗ 빨간 줄)
    w, h = 700, 86; im, d = card(w, h, dark=False); f = F(36 * SS, FB)
    (check_icon if good else x_icon)(d, 50 * SS, h * SS / 2, 25 * SS, GREEN if good else RED)
    d.text((94 * SS, h * SS / 2), text, font=f, fill=INK if good else (120, 120, 128), anchor="lm")
    if not good:
        tw = f.getlength(text); d.line([(94 * SS, h * SS / 2 + 2 * SS), (94 * SS + tw, h * SS / 2 + 2 * SS)], fill=RED, width=5 * SS)
    return shadowed(im.resize((w, h), Image.LANCZOS))

def tip_card(icon, text, col):               # 팁 카드(작은 아이콘 + 한 줄)
    f = F(38 * SS); tw = f.getlength(text); w = int(tw / SS) + 130; h = 92
    im, d = card(w, h); cx, cy = 52 * SS, h * SS / 2; r = 30 * SS
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col); icon(d, cx, cy, r)
    d.text((100 * SS, cy), text, font=f, fill="white", anchor="lm")
    return shadowed(im.resize((w, h), Image.LANCZOS))

def ic_noid(d, cx, cy, r):                   # 신분증 + 금지 사선
    d.rounded_rectangle((cx - r * .6, cy - r * .42, cx + r * .6, cy + r * .42), radius=r * .1, outline="white", width=int(r * .12))
    d.ellipse((cx - r * .45, cy - r * .22, cx - r * .15, cy + r * .08), fill="white")
    d.line([(cx - r * .62, cy + r * .62), (cx + r * .62, cy - r * .62)], fill="white", width=int(r * .14))
def ic_phone(d, cx, cy, r):
    d.rounded_rectangle((cx - r * .32, cy - r * .58, cx + r * .32, cy + r * .58), radius=r * .12, outline="white", width=int(r * .12))
    d.ellipse((cx - r * .07, cy + r * .36, cx + r * .07, cy + r * .5), fill="white")

def stamp():                                 # 빨간 'FAKE JOB' 도장
    f = F(74 * SS); t = "FAKE JOB"; tw = f.getlength(t); w, h = int(tw + 70 * SS), int(130 * SS)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6 * SS, 6 * SS, w - 6 * SS, h - 6 * SS), radius=18 * SS, outline=RED + (240,), width=9 * SS, fill=(255, 255, 255, 40))
    d.text((w / 2, h / 2 + 2 * SS), t, font=f, fill=RED + (240,), anchor="mm")
    # 도장 느낌: 군데군데 살짝 빠진 잉크
    rng = np.random.default_rng(7); a = np.asarray(im.getchannel("A")).astype(np.int16)
    holes = rng.random(a.shape) < 0.05; a[holes] = (a[holes] * 0.35).astype(np.int16); im.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    return im.resize((w // SS, h // SS), Image.LANCZOS).rotate(-11, resample=Image.BICUBIC, expand=True)

def source_tag():
    return shadowed(pill("FTC alert · Dec 10, 2026", 30, (18, 20, 26, 215), font=FB), r=8)

def badge(n): return shadowed(pill(f"TIP {n}/3", 34, TEAL + (255,), outline=(255, 255, 255, 230)), r=8)

def lock_icon(closed):
    s = 110 * SS; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2
    d.ellipse((4 * SS, 4 * SS, s - 4 * SS, s - 4 * SS), fill=GREEN + (245,), outline=(255, 255, 255, 255), width=4 * SS)
    lift = 0 if closed else 14 * SS
    d.arc((c - 20 * SS, c - 36 * SS - lift, c + 20 * SS, c + 4 * SS - lift), 180, 360, fill="white", width=8 * SS)
    d.line([(c + 16 * SS, c - 16 * SS - lift), (c + 16 * SS, c - 4 * SS)], fill="white", width=8 * SS)
    d.line([(c - 16 * SS, c - 16 * SS - lift), (c - 16 * SS, c - 6 * SS - (0 if closed else 6 * SS))], fill="white", width=8 * SS)
    d.rounded_rectangle((c - 27 * SS, c - 6 * SS, c + 27 * SS, c + 30 * SS), radius=7 * SS, fill="white")
    d.ellipse((c - 5 * SS, c + 5 * SS, c + 5 * SS, c + 15 * SS), fill=GREEN)
    return shadowed(im.resize((s // SS, s // SS), Image.LANCZOS), r=8)

def bubble(ndots):                           # 전화 말풍선(점 세 개가 차례로)
    w, h = 150 * SS, 112 * SS; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4 * SS, 4 * SS, w - 4 * SS, 84 * SS), radius=36 * SS, fill=(255, 255, 255, 245), outline=(30, 30, 36, 200), width=3 * SS)
    d.polygon([(40 * SS, 80 * SS), (66 * SS, 80 * SS), (36 * SS, 106 * SS)], fill=(255, 255, 255, 245))
    for i in range(3):
        col = MUST if i < ndots else (200, 200, 206); cx = (45 + i * 30) * SS
        d.ellipse((cx - 10 * SS, 34 * SS, cx + 10 * SS, 54 * SS), fill=col)
    return shadowed(im.resize((w // SS, h // SS), Image.LANCZOS), r=8)

def summary():
    rows = ["Real company URL", "No SSN before an offer", "Call a number you know"]
    w, h = 760, 300; im, d = card(w, h); f = F(40 * SS)
    for i, r in enumerate(rows):
        cy = (62 + i * 88) * SS; check_icon(d, 58 * SS, cy, 26 * SS, GREEN); d.text((104 * SS, cy), r, font=f, fill="white", anchor="lm")
    return [shadowed(im.resize((w, h), Image.LANCZOS))]

def logo(): return shadowed(pill("LUMIVANI", 30, (255, 255, 255, 235), fg=INK), r=6)

# ---------------------------------------------------------------- 대사(시작 시각)
LINES = json.load(open(os.path.join(HERE, "vo", "lines.json")))
STARTS = [2.10, 4.05, 6.30, 8.95, 10.45, 15.15, 16.55, 20.30, 21.80, 24.70, 27.20, 28.70]
SUBY = 1618

def sub_img(who, text):
    name, col = ("LUMI", TEAL) if who == "L" else ("BANI", MUST)
    f = F(39 * SS, FB); maxw = 1060 * SS; words = text.split(); lines, cur = [], ""
    for wd in words:
        tryl = (cur + " " + wd).strip()
        if f.getlength(tryl) > maxw - 150 * SS and cur: lines.append(cur); cur = wd
        else: cur = tryl
    lines.append(cur)
    tag = pill(name, 26, col + (255,), outline=(255, 255, 255, 220)); lh = 52 * SS
    w = int(max(f.getlength(l) for l in lines) + 40 * SS); h = int(lh * len(lines) + 20 * SS)
    tx = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(tx)
    for i, l in enumerate(lines):
        d.text((w / 2, 10 * SS + lh * i + lh / 2), l, font=f, fill="white", anchor="mm", stroke_width=5 * SS, stroke_fill=(0, 0, 0, 235))
    tx = tx.resize((w // SS, h // SS), Image.LANCZOS)
    out = Image.new("RGBA", (max(tx.width, tag.width), tag.height + 6 + tx.height), (0, 0, 0, 0))
    out.alpha_composite(tag, ((out.width - tag.width) // 2, 0)); out.alpha_composite(tx, ((out.width - tx.width) // 2, tag.height + 6))
    return out
SUBS = [(s, s + l[2] + 0.25, sub_img(l[0], l[1])) for s, l in zip(STARTS, LINES)]

ST, TAG = stamp(), source_tag()
B1, B2, B3 = badge(1), badge(2), badge(3)
U_BAD, U_GOOD = url_row("yourstore-jobs-hiring.xyz", False), url_row("careers.yourstore.com", True)
T2 = tip_card(ic_noid, "No SSN or bank # before an offer", RED)
T3 = tip_card(ic_phone, "Call a number you already know", TEAL)
LK0, LK1 = lock_icon(False), lock_icon(True)
BUB = [bubble(n) for n in range(4)]
SUM, LOGO = summary()[0], logo()
SLAM = 8.77

def overlay(fr, t):
    # 덮개 '탁' — 살짝 줌인(1.05)·작은 흔들림, 1초에 걸쳐 원래대로
    if SLAM <= t < SLAM + 1.1:
        u = t - SLAM; k = 1 + 0.05 * (ease(u / 0.07) if u < 0.07 else 1 - ease((u - 0.35) / 0.75))
        sh = 12 * math.exp(-u * 7) * math.sin(u * 70); w2, h2 = int(W * k), int(H * k)
        big = fr.resize((w2, h2), Image.BILINEAR); x0 = (w2 - W) // 2 + int(sh); y0 = int((h2 - H) * 0.55)
        fr = big.crop((x0, y0, x0 + W, y0 + H))
    out = fr.convert("RGBA")
    # FAKE JOB 도장(닫힌 노트북 위) 9.0~9.95
    if 8.98 <= t <= 9.95:
        u = t - 8.98; k = 1.5 - 0.5 * ease(u / 0.12); a = min(1.0, u / 0.06) * (1 - ease((t - 9.75) / 0.2))
        paste_c(out, alpha(scale(ST, k), a), 395, 985)
    # 출처 꼬리표(왼쪽 위) 9.2~13.0 — 옆에서 스르륵
    a = fade(t, 9.2, 13.0)
    if a: paste_c(out, alpha(TAG, a), 60 + TAG.width / 2 - 40 * (1 - ease((t - 9.2) / 0.3)), 215)
    # 팁 배지(오른쪽 위) — 1은 톡 튀어나옴, 2는 오른쪽에서 밀려옴, 3은 세로로 뒤집히며 등장
    bx = W - 50
    if 10.25 <= t <= 15.55:
        u = t - 10.25; b = scale(B1, 0.6 + 0.4 * pop(u / 0.4)); paste_c(out, alpha(b, fade(t, 10.25, 15.55, .08)), bx - B1.width / 2, 215)
    if 15.95 <= t <= 21.35:
        u = ease((t - 15.95) / 0.35); paste_c(out, alpha(B2, fade(t, 15.95, 21.35, .1)), bx - B2.width / 2 + 260 * (1 - u), 215)
    if 21.75 <= t <= 26.3:
        u = ease((t - 21.75) / 0.3); b = B3.resize((B3.width, max(2, int(B3.height * max(.05, u)))), Image.LANCZOS)
        paste_c(out, alpha(b, fade(t, 21.75, 26.3, .08)), bx - B3.width / 2, 215)
    # 팁1: 주소 카드 2줄(가짜 먼저 → 진짜)
    for img, t0, y in ((U_BAD, 12.2, 1295), (U_GOOD, 13.55, 1395)):
        if t0 <= t <= 15.55:
            u = t - t0; a = fade(t, t0, 15.55, .15); paste_c(out, alpha(img, a), W / 2, y + 30 * (1 - ease(u / 0.25)))
    # 팁2: 카드 + 지갑 닫힐 때 자물쇠 '철컥'
    a = fade(t, 17.0, 21.35)
    if a: paste_c(out, alpha(scale(T2, 0.85 + 0.15 * ease((t - 17.0) / 0.25)), a), W / 2, 1345)
    if 19.55 <= t <= 21.35:
        u = t - 19.55; ic = LK1 if u > 0.35 else LK0; ic = scale(ic, 0.7 + 0.3 * pop(u / 0.35))
        paste_c(out, alpha(ic, fade(t, 19.55, 21.35, .1)), 205, 1000)
    # 팁3: 전화 말풍선(점이 하나씩) + 카드
    if 22.0 <= t <= 24.6:
        n = int((t - 22.0) / 0.35) % 4; paste_c(out, alpha(BUB[n], fade(t, 22.0, 24.6, .15)), 610, 560)
    if 24.75 <= t <= 26.3:
        u = t - 24.75; paste_c(out, alpha(T3, fade(t, 24.75, 26.3, .15)), W / 2 - 120 * (1 - ease(u / 0.3)), 1345)
    # 마무리: 요약 3줄 + 로고
    if t >= 27.0:
        a = ease((t - 27.0) / 0.3); paste_c(out, alpha(SUM, a), W / 2, 1345 + 40 * (1 - a))
        paste_c(out, alpha(LOGO, ease((t - 27.6) / 0.3)), W / 2, 215)
    # 대사 자막
    for s, e, im in SUBS:
        if s - 0.05 <= t <= e:
            a = min(ease((t - s + 0.05) / 0.12), ease((e - t) / 0.12)); paste_c(out, alpha(im, a), W / 2, SUBY + im.height / 2 - 40)
    return out.convert("RGB")

# ---------------------------------------------------------------- 소리
SR = 48000
def mk_sfx(dur):
    x = np.zeros(int(SR * dur), np.float32); rng = np.random.default_rng(3)
    def add(t0, s, g=1.0):
        k = int(SR * t0); s = s[: len(x) - k]; x[k:k + len(s)] += (s * g).astype(np.float32)
    def env(n, a=0.01, r=0.5):
        e = np.ones(n, np.float32); ka = max(1, int(n * a)); e[:ka] = np.linspace(0, 1, ka); e *= np.exp(-np.linspace(0, 1, n) * r * 10); return e
    def tone(f0, f1, d, amp, r=0.4):
        n = int(SR * d); f = np.linspace(f0, f1, n); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.02, r) * amp
    def whoosh(d, amp):                            # 화면 속으로 '쏙'
        n = int(SR * d); nz = rng.standard_normal(n).astype(np.float32)
        from numpy.fft import rfft, irfft
        sp = rfft(nz); fr = np.fft.rfftfreq(n, 1 / SR); sp *= np.exp(-((fr - 1800) / 1500) ** 2); nz = irfft(sp, n)
        e = np.sin(np.linspace(0, np.pi, n)) ** 2; return nz / (np.abs(nz).max() + 1e-6) * e * amp + tone(900, 300, d, amp * 0.25, 0.2)
    def thunk(amp):
        n = int(SR * 0.25); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * (140 - 70 * tt / 0.25) * tt) * np.exp(-tt * 16)) * amp
    add(3.50, whoosh(0.32, 0.30)); add(3.98, whoosh(0.30, 0.26))              # 카드 두 장 '쏙'
    add(9.0, thunk(0.55))                                                       # 도장 '쾅'
    add(9.2, tone(1400, 1400, 0.08, 0.10, 0.6))                                 # 출처 꼬리표
    add(10.25, tone(700, 1300, 0.12, 0.16, 0.5))                                # 배지 1 '톡'
    add(12.2, tone(330, 300, 0.22, 0.14, 0.4) + tone(310, 280, 0.22, 0.10, 0.4))   # 가짜 주소 '삐빅'(낮게)
    add(13.55, tone(880, 880, 0.18, 0.12, 0.5)); add(13.65, tone(1320, 1320, 0.28, 0.12, 0.4))  # 진짜 주소 '딩동'
    add(15.95, whoosh(0.25, 0.12))                                              # 배지 2 미끄러짐
    add(19.85, tone(2400, 2200, 0.03, 0.25, 0.9)); add(19.9, thunk(0.3))       # 자물쇠 '철컥'
    add(21.75, tone(900, 1500, 0.10, 0.14, 0.5))                                # 배지 3
    for i in range(3): add(22.0 + i * 0.35, tone(1200 + i * 150, 1200 + i * 150, 0.06, 0.06, 0.7))
    add(27.0, tone(660, 660, 0.15, 0.10, 0.5)); add(27.12, tone(990, 990, 0.3, 0.10, 0.4))
    return x

def build_audio(dur, path):
    n = int(SR * dur)
    vo = np.zeros(n, np.float32); duck = np.zeros(n, np.float32)
    for s, l, i in zip(STARTS, LINES, range(len(LINES))):
        a, sr = sf.read(os.path.join(HERE, "vo", f"{i:02d}.wav"), dtype="float32")
        if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a).astype(np.float32)
        k = int(s * SR); a = a[: n - k]; vo[k:k + len(a)] += a; duck[k:k + len(a)] = 1
    from scipy.ndimage import uniform_filter1d
    duck = np.clip(uniform_filter1d(duck, int(SR * 0.3)) * 1.6, 0, 1)
    rms_vo = np.sqrt((vo[duck > 0.5] ** 2).mean())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", BGM, "-t", str(dur + 1), "-ac", "1", "-ar", str(SR), "/tmp/w/bgm.wav"], check=True)
    bg, _ = sf.read("/tmp/w/bgm.wav", dtype="float32"); bg = np.pad(bg, (0, max(0, n - len(bg))))[:n]
    bg *= rms_vo * 10 ** (-18 / 20) / (np.sqrt((bg ** 2).mean()) + 1e-9)
    bg *= (1 - 0.35 * duck); fo = int(SR * 1.5); bg[-fo:] *= np.linspace(1, 0, fo); bg[: int(SR * 0.3)] *= np.linspace(0, 1, int(SR * 0.3))
    ca, sr = sf.read("/tmp/w/clipaudio.wav", dtype="float32"); ca = ca.mean(1) if ca.ndim > 1 else ca
    ca = np.pad(ca, (0, max(0, n - len(ca))))[:n]; ca *= rms_vo * 10 ** (-12 / 20) / (np.sqrt((ca ** 2).mean()) + 1e-9)
    ca *= (1 - 0.6 * duck)
    sfx = mk_sfx(dur) * rms_vo / 0.12
    mix = vo + bg + ca + sfx
    sf.write(path, np.stack([mix, mix], 1), SR)

if __name__ == "__main__":
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "/tmp/w/base.mp4"], capture_output=True, text=True).stdout)
    if os.environ.get("STILLS"):
        for t in [float(v) for v in os.environ["STILLS"].split(",")]:
            r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", "/tmp/w/base.mp4", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            overlay(Image.frombytes("RGB", (W, H), r), t).save(f"/tmp/w/still_{t:05.2f}.jpg", quality=85)
        sys.exit()
    build_audio(dur, "/tmp/w/mix.wav")
    rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", "/tmp/w/base.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "/tmp/w/mix.wav",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    i = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        wr.stdin.write(overlay(Image.frombytes("RGB", (W, H), b), i / FPS).tobytes()); i += 1
    wr.stdin.close(); wr.wait(); print("frames", i, OUT)

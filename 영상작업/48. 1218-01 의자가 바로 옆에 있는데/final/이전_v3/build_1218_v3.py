# -*- coding: utf-8 -*-
r"""1218-01 「의자가 바로 옆에 있는데」 v2 조립 (2026-12-18, 사용자 피드백 반영) — 대사 없는 루미·바니 꽁트
구성: A w1 발견 → B w2 시도1(까치발) → C w3 시도2(발버둥) → D v4 시도3(철퍼덕) → E w5 바니가 구석 의자를 끌고 옴
      → F v5 바니가 통을 꺼냄 → G v6 → H v6e. 바로 컷, 16fps → 32fps 보간 후 30fps 재생(K=32/30)
화면: 왼쪽 위 "Attempt 1/2/3", 구석 의자 말풍선(B 😑 · C 🤦 · D "I'm RIGHT HERE."), E 처음 의자 노란 테두리 깜빡 + "HERE!",
      E 바니 말풍선 "Ugh... just use THIS.", H 마지막 1초 "..."
소리: 효과음 합성 + BGM 3번 driving-ambition(D에서 살짝 키움, G 시작에서 뚝) + G~H 귀뚜라미, 최종 -15 LUFS
사용: D:\AI\ComfyUI_windows_portable\python_embeded\python.exe -X utf8 run.py build_1218.py [preview 시각,시각…]"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.join(HERE, "_build"); FIN = os.path.join(HERE, "final")
EP = "1218-01"; W, H, FPS, SR = 1080, 1920, 30, 48000
FB = os.path.join(HERE, "..", "fonts", "Inter-Bold.otf"); FXB = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
EMO = r"C:\Windows\Fonts\seguiemj.ttf"
BGM = os.path.join(HERE, "mixkit-driving-ambition-32_bgm.mp3")
LUFS = -15.0
K = 32 / 30                                   # 원본 1초 → 영상 1.0667초
W4_S0, W4_LEN = 1.0, 3.9                      # w4 쓰는 구간(원본 초) — 영상선택.txt
# (클립, 원본 시작 초, 쓰는 길이 초) — 1218-01_영상선택.txt 구간
CLIPS = [("w1", 1.25, 2.5), ("w2", 0, 3.8), ("w3", 0, 3.4), ("w4", W4_S0, W4_LEN), ("v4", 0, 5.0), ("w5", 0, 5.0), ("v5", 0, 4.5), ("v6", 0, 4.0), ("v6e", 0, 4.0)]
# v3(12/18 22:48): w4 = Attempt 2 마무리로 냉장고 문을 기어오르다 거의 닿고 → 쭉 미끄러져 내려옴. 40초 안쪽 맞추려고 w1 앞 0.5초·v6 1초·w2·w3 끝을 줄임
S0 = {c: s for c, s, _ in CLIPS}
FZ = {"w5": 1.15}                            # 클립 첫 장면을 멈춰 두는 초(w5: 의자 노란 테두리가 깜빡이는 동안 — 의자가 0.9초부터 움직여서)
NF = {c: round((L * K + FZ.get(c, 0)) * FPS) for c, _, L in CLIPS}
ST = {}; _f = 0
for c, _, _ in CLIPS: ST[c] = _f / FPS; _f += NF[c]
TOTAL = _f / FPS
def T(c, s): return ST[c] + FZ.get(c, 0) + (s - S0[c]) * K   # 클립 c의 원본 s초 → 영상 시각(멈춤 뒤)
def END(c): return ST[c] + NF[c] / FPS

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- 1) 클립 잇기 (보간본 → 1080x1920)
def base():
    out = os.path.join(WORK, "base.mp4")
    ins, f = [], ""
    for i, (c, s0, _) in enumerate(CLIPS):
        src = os.path.join(WORK, f"보간_{c}.mp4")
        if not os.path.exists(src):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, f"{EP}_{c}.mp4"), "-vf",
                            "minterpolate=fps=32:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,setpts=N/30/TB",
                            "-r", "30", "-an", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", src], check=True)
        ins += ["-i", src]
        f += (f"[{i}:v]fps=30,trim=start_frame={round(s0 * 32)},setpts=PTS-STARTPTS,tpad=start_mode=clone:start_duration={FZ.get(c, 0)}:stop_mode=clone:stop_duration=1,"
              f"trim=end_frame={NF[c]},setpts=PTS-STARTPTS,scale={W}:{H}:flags=lanczos,setsar=1[v{i}];")
    n = len(CLIPS); f += "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1[v]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", f, "-map", "[v]", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", out], check=True)
    return out

# ---------------------------------------------------------------- 2) 화면 위 표시
def tag(text):
    s = 2; f = ImageFont.truetype(FB, 38 * s); tw = f.getlength(text); w, h = int(tw + 56 * s), int(66 * s)
    im = Image.new("RGBA", (w + 40 * s, h + 40 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20 * s, 24 * s, 20 * s + w, 24 * s + h), radius=h // 2, fill=(0, 0, 0, 70)); im = im.filter(ImageFilter.GaussianBlur(10))
    d = ImageDraw.Draw(im); d.rounded_rectangle((20 * s, 20 * s, 20 * s + w, 20 * s + h), radius=h // 2, fill=(20, 22, 28, 190), outline=(255, 255, 255, 110), width=2 * s)
    d.text((20 * s + w / 2, 20 * s + h / 2), text, font=f, fill="white", anchor="mm")
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)
TAGS = [(tag(f"Attempt {n}"), c, e) for n, c, e in ((1, "w2", "w2"), (2, "w3", "w4"), (3, "v4", "v4"))]   # (글자, 시작 클립, 끝 클립)
TAG_Y, TAG_X = 250, 40                     # 위쪽 안전 영역 왼쪽(가운데는 냉장고 위 빨간 통을 가림)

# 말풍선 — 흰 둥근 칸 + 꼬리(말하는 쪽을 가리킴). 화면 좌표: 칸 가운데 (cx, cy), 크기 (bw, bh), 꼬리 끝 (tx, ty)
def bubble(bw, bh, tip, cx, cy, content):
    s = 2; pad = 30
    x0 = min(cx - bw / 2, tip[0]) - pad; y0 = min(cy - bh / 2, tip[1]) - pad
    x1 = max(cx + bw / 2, tip[0]) + pad; y1 = max(cy + bh / 2, tip[1]) + pad
    im = Image.new("RGBA", (int((x1 - x0) * s), int((y1 - y0) * s)), (0, 0, 0, 0))
    L = lambda x, y: ((x - x0) * s, (y - y0) * s)
    bx0, by0 = L(cx - bw / 2, cy - bh / 2); bx1, by1 = L(cx + bw / 2, cy + bh / 2); r = min(bw, bh) * .38 * s
    tp = L(*tip); c = L(cx, cy)                # 꼬리 밑동: 칸 가운데→꼬리 끝 방향의 가장자리 근처, 폭 46
    ang = math.atan2(tp[1] - c[1], tp[0] - c[0]); nx, ny = -math.sin(ang), math.cos(ang)
    bdx, bdy = math.cos(ang) * min(bw, bh) * .28 * s, math.sin(ang) * min(bw, bh) * .28 * s
    base_ = (c[0] + bdx, c[1] + bdy); hw = 23 * s
    tri = [(base_[0] + nx * hw, base_[1] + ny * hw), tp, (base_[0] - nx * hw, base_[1] - ny * hw)]
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)          # 그림자
    d.rounded_rectangle((bx0, by0 + 6 * s, bx1, by1 + 6 * s), radius=r, fill=(0, 0, 0, 80)); d.polygon([(p[0], p[1] + 6 * s) for p in tri], fill=(0, 0, 0, 80))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8 * s)))
    d = ImageDraw.Draw(im); ow = 5 * s; ink = (40, 34, 30, 255)
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=r, fill=ink); d.polygon(tri, fill=ink)
    # 꼬리 테두리: 같은 삼각형을 안쪽으로 줄여 흰색
    tri_in = [(base_[0] + nx * (hw - ow) - math.cos(ang) * ow * 2, base_[1] + ny * (hw - ow) - math.sin(ang) * ow * 2),
              (tp[0] - math.cos(ang) * ow * 2.2, tp[1] - math.sin(ang) * ow * 2.2),
              (base_[0] - nx * (hw - ow) - math.cos(ang) * ow * 2, base_[1] - ny * (hw - ow) - math.sin(ang) * ow * 2)]
    d.rounded_rectangle((bx0 + ow, by0 + ow, bx1 - ow, by1 - ow), radius=r - ow, fill="white"); d.polygon(tri_in, fill="white")
    content(im, d, c, s)
    im = im.resize((im.width // s, im.height // s), Image.LANCZOS)
    return im, (tip[0] - x0, tip[1] - y0), (x0, y0)

def emoji(ch, size):
    def draw(im, d, c, s):
        f = ImageFont.truetype(EMO, 109); e = Image.new("RGBA", (150, 150), (0, 0, 0, 0)); ImageDraw.Draw(e).text((75, 75), ch, font=f, embedded_color=True, anchor="mm")
        e = e.crop(e.getbbox()); k = size * s / max(e.size); e = e.resize((max(1, int(e.width * k)), max(1, int(e.height * k))), Image.LANCZOS)
        im.alpha_composite(e, (int(c[0] - e.width / 2), int(c[1] - e.height / 2)))
    return draw
def words(lines, size, color=(40, 34, 30)):
    def draw(im, d, c, s):
        f = ImageFont.truetype(FXB, size * s); lh = size * 1.12 * s; y = c[1] - lh * (len(lines) - 1) / 2
        for ln in lines:
            if isinstance(ln, tuple):                         # (글자, 색)
                d.text((c[0], y), ln[0], font=f, fill=ln[1], anchor="mm")
            else: d.text((c[0], y), ln, font=f, fill=color, anchor="mm")
            y += lh
    return draw

RED = (226, 54, 44)
# (클립, 원본 시작 초, 원본 끝 초, 칸 크기, 꼬리 끝, 칸 가운데, 내용) — 위치는 _build/geo 프레임에서 잰 값(1080 기준)
BUBBLES = [
    ("w2", 1.0, 3.7, (230, 180), (125, 995), (150, 840), emoji("😑", 128)),            # 구석 의자: 답답한 무표정
    ("w3", 1.4, ("w4", W4_S0 + W4_LEN - .1), (230, 180), (120, 885), (145, 720), emoji("🤦", 140)),            # 구석 의자: 얼굴 감싸기
    ("v4", 2.15, 4.45, (300, 175), (125, 560), (375, 480), words(["I'm", ("RIGHT", RED), "HERE."], 44)),   # 앞 의자가 말함
]
BUB = []
for c, a, b, sz, tip, cen, cont in BUBBLES:
    im, tipl, _ = bubble(sz[0], sz[1], tip, cen[0], cen[1], cont); BUB.append((T(c, a), T(*b) if isinstance(b, tuple) else T(c, b), im, tipl, tip))   # 끝을 (클립, 초)로 주면 다음 클립까지 이어짐

def bub_draw(out, im, tipl, tip, t, t0, t1):
    if not (t0 <= t <= t1): return
    u = (t - t0) / .2; v = (t1 - t) / .14
    if u < .65: k = .5 + .58 * ease(u / .65)              # 뽁: 작게 → 살짝 커졌다 → 제자리
    elif u < 1: k = 1.08 - .08 * ease((u - .65) / .35)
    else: k = 1
    a = min(1, ease(u * 1.6), ease(v))
    if v < 1: k *= .9 + .1 * ease(v)
    if k != 1: im2 = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)
    else: im2 = im
    if a < 1: im2 = im2.copy(); im2.putalpha(im2.getchannel("A").point(lambda q: int(q * a)))
    out.alpha_composite(im2, (int(round(tip[0] - tipl[0] * k)), int(round(tip[1] - tipl[1] * k))))

# ---- E: 구석 의자 노란 테두리 깜빡 (w5 첫 프레임에서 의자 윤곽을 따서 만든 그림, glow_w5.png)
GLOW_ON = [(.04, .22), (.31, .49), (.58, .76), (.85, 1.08)]   # w5 시작부터 영상 초(멈춘 장면 위) — 켜짐 4번, 약 0.27초 간격
GLOW = None; HERE_TXT = None; GLOW_XY = (290.5, 1456); HERE_XY = (800, 1290)   # glow2.py가 알려 준 가운데 / "← HERE!"는 의자 오른쪽(얼굴·몸 피해서)
BANI = ("w5", 1.3, 4.45, (370, 235), (640, 650), (875, 500))   # 냉장고 흰 면 위, 꼬리는 바니 머리 쪽
def load_glow():
    global GLOW, HERE_TXT, GLOW_XY
    p = os.path.join(WORK, "glow_w5.png")
    if os.path.exists(p):
        GLOW = Image.open(p).convert("RGBA")
        HERE_TXT = here_text()

def here_text():
    s = 2; f = ImageFont.truetype(FXB, 64 * s); w = int(f.getlength("← HERE!") + 40 * s); h = 100 * s
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), "← HERE!", font=f, fill=(255, 216, 40, 255), anchor="mm", stroke_width=7 * s, stroke_fill=(40, 30, 10, 255))
    return im.resize((w // s, h // s), Image.LANCZOS)

# v6e 마지막 1초 "..." — 루미 머리 오른쪽 위(냉장고 흰 면 위라 진한 점 + 흰 테두리)
DOT_X, DOT_Y, DOT_GAP = 640, 520, 34
def dot():
    s = 3; r = 10 * s; im = Image.new("RGBA", (2 * r + 8 * s, 2 * r + 8 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = im.width / 2
    d.ellipse((c - r - 3 * s, c - r - 3 * s, c + r + 3 * s, c + r + 3 * s), fill=(255, 255, 255, 230)); d.ellipse((c - r, c - r, c + r, c + r), fill=(44, 44, 50, 255))
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)
DOT = dot()

def put(out, im, cx, cy, a=1.0):
    if a <= .004: return
    if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    out.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))

def overlay(fr, t):
    out = fr.convert("RGBA")
    for im, c, e in TAGS:
        t0, t1 = ST[c] + .12, END(e) - .05
        if t0 <= t <= t1: put(out, im, TAG_X + im.width / 2, TAG_Y + 14 * (1 - ease((t - t0) / .2)), min(ease((t - t0) / .15), ease((t1 - t) / .15)))
    for t0, t1, im, tipl, tip in BUB: bub_draw(out, im, tipl, tip, t, t0, t1)
    if GLOW is not None:
        for a, b in GLOW_ON:
            t0, t1 = ST["w5"] + a, ST["w5"] + b
            if t0 <= t < t1:
                u = (t - t0) / (t1 - t0); al = min(1, u / .25, (1 - u) / .25)       # 빠르게 켜졌다 꺼짐
                put(out, GLOW, GLOW_XY[0], GLOW_XY[1], al); put(out, HERE_TXT, HERE_XY[0], HERE_XY[1], al)
    if BANI is not None:
        bub_draw(out, *BANI_IMG, t, T("w5", BANI[1]), T("w5", BANI[2]))
    d0 = TOTAL - 1.0
    for i in range(3):
        ti = d0 + .1 + i * .25
        if t >= ti: put(out, DOT, DOT_X + i * DOT_GAP, DOT_Y - 6 * (1 - ease((t - ti) / .12)), ease((t - ti) / .1))
    return out.convert("RGB")

# ---------------------------------------------------------------- 3) 효과음
rng = np.random.default_rng(1218)
def tt(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi):                            # 간단한 FFT 대역 통과
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def nz(d): return rng.standard_normal(int(d * SR))
def att(x, a=.004):
    k = max(1, int(a * SR)); x = x.copy(); x[:k] *= np.linspace(0, 1, k); return x
def norm(x, a): return x / (np.abs(x).max() + 1e-9) * a

def s_tak(a=.55):                              # 깡통 '탁'
    x = tt(.18); body = np.sin(2 * np.pi * 520 * x) * np.exp(-x * 40) + .6 * np.sin(2 * np.pi * 1310 * x) * np.exp(-x * 55)
    return norm(att(body + bp(nz(.18), 1500, 6000) * np.exp(-x * 90) * 1.5, .001), a)
def s_thud(a=.6, f0=95, d=.3):                 # 바닥에 '쿵/털썩'
    x = tt(d); s = np.sin(2 * np.pi * (f0 * x - f0 * .35 * x ** 2 / d)) * np.exp(-x * 13) + bp(nz(d), 150, 1500) * np.exp(-x * 30) * .7
    return norm(att(s, .002), a)
def s_whoosh(d=.35, a=.4, lo=500, hi=2600, up=False):   # '슝' / 커지는 '슈우웅'
    x = tt(d); n = nz(d); out = np.zeros_like(x); seg = int(.04 * SR)
    for i in range(0, len(x), seg // 2):
        u = i / len(x); c = lo + (hi - lo) * (u if up else math.sin(math.pi * u))
        w = np.hanning(seg)[:len(x) - i] if i + seg > len(x) else np.hanning(seg)
        out[i:i + len(w)] += bp(n[i:i + len(w)], c * .6, c * 1.5) * w
    env = (x / d) ** 2.2 if up else np.sin(np.pi * x / d) ** 1.5
    if up: env = env * np.minimum(1, (d - x) / .05)
    return norm(out * env, a)
def s_squeak(d=.9, a=.28, f0=1150, f1=820):     # 털이 냉장고 문에 쓸리는 '끼이익'
    x = tt(d); f = f0 + (f1 - f0) * x / d + 40 * np.sin(2 * np.pi * 7 * x) + np.cumsum(rng.standard_normal(len(x))) * .05
    ph = 2 * np.pi * np.cumsum(f) / SR; s = np.sin(ph) + .45 * np.sin(2 * ph) + .25 * np.sin(3 * ph)
    rough = .6 + .4 * np.abs(np.sin(2 * np.pi * 23 * x + np.sin(2 * np.pi * 3 * x)))
    env = np.minimum(1, x / .04) * np.minimum(1, (d - x) / .12)
    return norm(s * rough * env + bp(nz(d), 2000, 7000) * .08 * env, a)
def s_splat(a=.75):                            # '철퍼덕'
    x = tt(.45); low = np.sin(2 * np.pi * (85 * x - 25 * x ** 2)) * np.exp(-x * 11)
    wet = bp(nz(.45), 300, 3500) * np.exp(-x * 18) * (1 + .6 * np.sin(2 * np.pi * 31 * x)); s = low + wet * .9
    for k in (.03, .07, .12): i = int(k * SR); s[i:i + 600] += bp(nz(600 / SR), 800, 4000) * np.exp(-np.arange(600) / 120) * .5
    return norm(att(s, .001), a)
def s_scramble(d=.7, a=.22, gap=.055, lo=900, hi=4500):   # 발톱 '타닥타닥 / 득득득'
    o = np.zeros(int(d * SR)); t0 = 0
    while t0 < d - .05:
        x = tt(.035); i = int(t0 * SR); c = bp(nz(.035), lo, hi) * np.exp(-x * 120) * (.6 + .4 * rng.random()); o[i:i + len(c)] += c[:len(o) - i]; t0 += gap + rng.random() * gap * .5
    env = np.minimum(1, tt(d) / .08) * np.minimum(1, (d - tt(d)) / .1)
    return norm(o * env, a)
def s_hop(a=.3):                               # '폴짝'
    x = tt(.16); f = 330 + 500 * (x / .16) ** .7; return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / .16) ** .8, a)
def s_step(a=.16):                             # 부드러운 발소리
    x = tt(.07); return norm(bp(nz(.07), 200, 1800) * np.exp(-x * 60) + np.sin(2 * np.pi * 140 * x) * np.exp(-x * 50) * .6, a)
def s_crickets(d, a=.05):                       # 귀뚜라미 두 마리
    o = np.zeros(int(d * SR))
    for f, per, off in ((4350, .78, .15), (4900, 1.05, .55)):
        t0 = off
        while t0 < d - .2:
            for p in range(3):
                x = tt(.028); i = int((t0 + p * .045) * SR); c = np.sin(2 * np.pi * f * x) * np.sin(np.pi * x / .028) ** 2
                o[i:i + len(c)] += c[:len(o) - i] * (1 if f < 4500 else .7)
            t0 += per * (.9 + .2 * rng.random())
    return o / (np.abs(o).max() + 1e-9) * a
def s_pop(a=.3):                               # 말풍선 '뽁'
    x = tt(.09); f = 380 + 900 * (x / .09) ** .5; s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 38)
    return norm(att(s, .0015), a)
def s_ding(a=.22, f0=1975):                     # 반짝 '띠링'
    x = tt(.45); s = (np.sin(2 * np.pi * f0 * x) + .5 * np.sin(2 * np.pi * f0 * 1.5 * x) * np.exp(-x * 6) + .25 * np.sin(2 * np.pi * f0 * 2.76 * x) * np.exp(-x * 14)) * np.exp(-x * 7)
    return norm(att(s, .002), a)
def s_sigh(a=.3, d=1.0):                       # '하아…' 한숨(숨소리)
    x = tt(d); n = nz(d); env = np.minimum(1, x / .12) * np.exp(-np.maximum(0, x - .15) * 3.2) * np.minimum(1, (d - x) / .1)
    s = bp(n, 250, 1400) * .9 + bp(n, 1400, 3200) * .35
    return norm(s * env * (1 - .25 * x / d), a)
def s_drag(d=2.0, a=.28):                      # 의자 끌리는 '드르륵'
    o = np.zeros(int(d * SR)); t0 = 0
    while t0 < d - .03:
        x = tt(.03); i = int(t0 * SR); c = (bp(nz(.03), 180, 1400) + .5 * np.sin(2 * np.pi * (120 + 40 * rng.random()) * x)) * np.exp(-x * 90); o[i:i + len(c)] += c[:len(o) - i]; t0 += .028 + rng.random() * .018
    y = tt(d); env = np.minimum(1, y / .08) * np.minimum(1, (d - y) / .12) * (.75 + .25 * np.sin(2 * np.pi * 1.7 * y))
    return norm(o * env + bp(nz(d), 80, 400) * env * .5, a)

def s_climb(d=1.3, a=.3):                      # 기어오르는 '박박박' — 발톱 소리가 점점 빠르고 높아짐
    o = np.zeros(int(d * SR)); t0 = 0
    while t0 < d - .04:
        u = t0 / d; x = tt(.04); i = int(t0 * SR); c = bp(nz(.04), 700 + 1500 * u, 3500 + 2500 * u) * np.exp(-x * 100) * (.7 + .3 * u)
        o[i:i + len(c)] += c[:len(o) - i]; t0 += .085 - .04 * u + rng.random() * .015
    return norm(o, a)
W4_UP, W4_TOP, W4_SLIDE, W4_LAND = 1.15, 2.15, 2.4, 4.2   # w4 원본 초: 오르기 시작 / 거의 닿음 / 미끄러지기 시작 / 바닥
W4_SFX = [(T("w4", W4_UP), s_climb(W4_TOP - W4_UP, .3)),
          (T("w4", W4_SLIDE), s_squeak(W4_LAND - W4_SLIDE, .32, 1350, 620)),        # 길게 '끼이이익' 내려감
          (T("w4", W4_SLIDE), s_whoosh(W4_LAND - W4_SLIDE, .12, 1800, 500)),
          (T("w4", W4_LAND), s_thud(.6, 90, .35))]                                     # 털썩

SFX = [  # (영상 시각, 소리) — 시각은 0.25초 간격 프레임으로 확인한 실제 동작
    (T("w2", .3), s_scramble(3.6, .12, .07, 1200, 5000)),            # 까치발로 발톱 득득득(떨림)
    (T("w3", .9), s_whoosh(.3, .34)), (T("w3", 1.2), s_scramble(2.3, .24, .045)),   # 점프 → 미친 듯 긁기
    (T("w3", 2.2), s_squeak(.7, .22, 1250, 900)),
] + W4_SFX + [
    (T("v4", .75), s_whoosh(1.3, .5, 300, 2800, up=True)),           # 커지는 '슈우웅'
    (T("v4", 2.0), s_splat()),                                       # 철퍼덕
    (T("v4", 3.1), s_squeak(1.5, .32, 1100, 700)), (T("v4", 4.65), s_thud(.6, 85, .35)),
] + [(t0 + .02, s_pop(.3)) for t0, *_ in BUB] + [(T("w5", BANI[1]) + .02, s_pop(.3))]
W5_SFX = [("w5", .95, s_sigh(.32, 1.0)), ("w5", 1.0, s_drag(3.4, .26))]   # 멈춤 풀리면 한숨 + 의자 끌기(1.0~4.4초)
V5_SFX = [("v5", 2.3, s_hop(.28)), ("v5", 2.65, s_thud(.3, 150, .2))] + [("v5", 2.95 + i * .25, s_step(.16 * (1 - i * .15))) for i in range(5)]

def audio(path):
    import soundfile as sf
    n = int(TOTAL * SR); fx = np.zeros(n)
    allfx = SFX + [(ST["w5"] + a, s_ding(.22, 1975 * (1.0 + .06 * k))) for k, (a, _) in enumerate(GLOW_ON)] + [(T(c, s), x) for c, s, x in W5_SFX + V5_SFX]
    for t0, s in allfx:
        i = int(t0 * SR); s = s[:n - i]; fx[i:i + len(s)] += s
    raw = os.path.join(WORK, "bgm.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", BGM, "-t", str(TOTAL + 1), "-ac", "2", "-ar", str(SR), raw], check=True)
    bg, _ = sf.read(raw, dtype="float64"); bg = np.pad(bg, ((0, max(0, n - len(bg))), (0, 0)))[:n]
    cut = int(ST["v6"] * SR)
    bg *= 10 ** (-24 / 20) / (np.sqrt(np.mean(bg[:cut] ** 2)) + 1e-9)          # BGM 평균 -24dBFS
    g = np.ones(n); a0, a1 = int(ST["v4"] * SR), int(ST["w5"] * SR); r = int(.4 * SR)
    g[a0:a1] = 10 ** (3 / 20); g[a0:a0 + r] = np.linspace(1, 10 ** (3 / 20), r); g[a1 - r:a1] = np.linspace(10 ** (3 / 20), 1, r)   # 시도3 동안 +3dB
    g[:int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR)); f = int(.015 * SR); g[cut - f:cut] *= np.linspace(1, 0, f); g[cut:] = 0   # G 시작에서 '뚝'
    bg *= g[:, None]
    cr = np.zeros(n); c = s_crickets(TOTAL - ST["v6"] - .35, .13); i = cut + int(.35 * SR); cr[i:i + len(c)] = c[:n - i]
    mono = fx + cr; mix = bg + mono[:, None]
    sf.write(path, mix.astype(np.float32), SR, subtype="FLOAT")

def measure(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
    return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])

load_glow()
if BANI is not None:
    _im, _tl, _ = bubble(BANI[3][0], BANI[3][1], BANI[4], BANI[5][0], BANI[5][1], words(["Ugh...", "just use", ("THIS.", RED)], 47))
    BANI_IMG = (_im, _tl, BANI[4])

# ---------------------------------------------------------------- 실행
if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True); os.makedirs(FIN, exist_ok=True)
    print("길이 %.3f초 / 시작:" % TOTAL, {c: round(ST[c], 3) for c in ST})
    b = os.path.join(WORK, "base.mp4")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        if not os.path.exists(b): base()
        os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
        for t in map(float, sys.argv[2].split(",")):
            r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", b, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            overlay(Image.frombytes("RGB", (W, H), r), t).save(os.path.join(HERE, "preview", f"t{t:05.2f}.jpg"), quality=88)
        sys.exit()
    b = base(); wav = os.path.join(WORK, "mix.wav"); audio(wav)
    vid = os.path.join(WORK, "v.mp4")
    rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", b, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    i = 0
    while True:
        fr = rd.stdout.read(W * H * 3)
        if len(fr) < W * H * 3: break
        wr.stdin.write(overlay(Image.frombytes("RGB", (W, H), fr), i / FPS).tobytes()); i += 1
    wr.stdin.close(); wr.wait(); print("frames", i)
    out = os.path.join(FIN, f"{EP}_final.mp4"); g2 = LUFS - measure(wav)[0]
    for _ in range(5):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", f"volume={g2:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000",
                        "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True)
        I, P = measure(out)
        if abs(I - LUFS) < .25: break
        g2 += LUFS - I
    print(f"음량 {I:.1f} LUFS / 최대 {P:.1f} dBTP"); print("done", out)

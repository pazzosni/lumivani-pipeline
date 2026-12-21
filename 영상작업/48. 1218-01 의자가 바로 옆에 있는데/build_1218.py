# -*- coding: utf-8 -*-
r"""1218-01 「의자가 바로 옆에 있는데」 v4 조립 (2026-12-19, 사용자 피드백 반영) — 대사 없는 루미·바니 꽁트
v4: 모든 클립을 0.125초 간격으로 다시 검수(몸 방향 뒤집힘·늘어남·순간이동·표정·동작) → 조건 어긋난 클립은 다시 뽑음(1218-01_영상선택.txt 조건표)
구성: a1 발견 → a2 Attempt 1 까치발 → a4 Attempt 2 이어서 기어오르다 미끄러짐 → x4 Attempt 3 뒷모습 점프·매달림·미끄러짐
      → c1 바니 한숨·구석 의자 쳐다봄(의자 테두리 빛남 깜빡 5번) → c2 의자 끌고 옴 → c3 의자 올라섬 → c4 통 꺼내 안음 → c5 내려와 나감(루미 눈으로 따라감)
      → g 루미가 그제야 의자 올라가 봄 = 텅 빔, 마지막 "..."
      바니 과정 c1~c5·g는 앞 클립 마지막 프레임에서 이어 뽑음. 16fps → 32fps 보간 후 30fps 재생(K=32/30)
소리: BGM 없음(사용자 요청) — 효과음만 + 끝 귀뚜라미, 최종 -15 LUFS
사용: D:\AI\ComfyUI_windows_portable\python_embeded\python.exe -X utf8 run.py build_1218.py [preview 시각,시각…]"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.join(HERE, "_build"); FIN = os.path.join(HERE, "final")
EP = "1218-01"; W, H, FPS, SR = 1080, 1920, 30, 48000
FB = os.path.join(HERE, "..", "fonts", "Inter-Bold.otf"); FXB = os.path.join(HERE, "..", "fonts", "Inter-ExtraBold.otf")
EMO = r"C:\Windows\Fonts\seguiemj.ttf"
LUFS = -15.0
# (클립, 원본 시작 초, 쓰는 길이 초) — 1218-01_영상선택.txt 구간
CLIPS = [("a1", 0.4, 1.2), ("a2", 0.3, 1.3), ("a4", 0.5, 2.0), ("x4", 0.45, 2.1), ("c1", 1.25, 1.75), ("c2", 1.4, 3.15), ("c3", 0, 2.8), ("c4", 0.2, 2.4), ("c5", 0.8, 2.8), ("g", 0.5, 1.75), ("h", 0.25, 1.6)]
S0 = {c: s for c, s, _ in CLIPS}
SP = {"a1": 1.3, "a2": 1.0, "a4": 1.0, "x4": 1.0, "c1": 1.5, "c2": 1.5, "c3": 1.6, "c4": 1.0, "c5": 1.4, "g": 1.0, "h": 1.2}                                   # v6 템포: 클립별 재생 배율 (원본 16fps = 실제 속도 기준, 1.3~1.6배)
FZ = {"h": 0.8}                                   # 클립 끝을 멈춰 두는 초(마지막 "..." 동안)
NF = {c: round((L / SP[c] + FZ.get(c, 0)) * FPS) for c, _, L in CLIPS}
ST = {}; _f = 0
for c, _, _ in CLIPS: ST[c] = _f / FPS; _f += NF[c]
TOTAL = _f / FPS
def T(c, s): return ST[c] + (s - S0[c]) / SP[c]  # 클립 c의 원본 s초 → 영상 시각
def END(c): return ST[c] + NF[c] / FPS

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- 1) 클립 잇기 (보간본 → 1080x1920)
def base():
    out = os.path.join(WORK, "base.mp4")
    ins, f = [], ""
    for i, (c, s0, L) in enumerate(CLIPS):
        sp = SP[c]; clip = os.path.join(HERE, f"{EP}_{c}.mp4")
        src = os.path.join(WORK, f"속도_{c}_{s0}_{L}_{sp}.mp4")      # 구간 자르고 → 배속 → 30fps 보간
        if not os.path.exists(src) or os.path.getmtime(src) < os.path.getmtime(clip):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(s0), "-t", str(L + .1), "-i", clip, "-vf",
                            f"setpts=(PTS-STARTPTS)/{sp},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none",
                            "-r", "30", "-an", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", src], check=True)
        ins += ["-i", src]
        f += (f"[{i}:v]trim=end_frame={round(L / sp * FPS)},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={FZ.get(c, 0) + 1},"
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


TAGS = [(tag(f"Attempt {n}"), c) for n, c in ((1, "a2"), (2, "a4"), (3, "x4"))]   # (글자, 클립)
TAG_Y, TAG_X = 250, 40                     # 위쪽 안전 영역 왼쪽(가운데는 냉장고 위 빨간 통을 가림)

RED = (226, 54, 44)
# (클립, 원본 시작 초, 원본 끝 초, 칸 크기, 꼬리 끝, 칸 가운데, 내용) — 위치는 _build/geo 프레임에서 잰 값(1080 기준), 꼬리는 구석 의자 등받이 위
BUBBLES = [
    ("a2", 0.55, 1.6, (230, 180), (130, 990), (150, 820), emoji("😑", 128)),               # Attempt 1: 구석 의자 답답한 무표정
    ("a4", 1.0, 2.5, (230, 180), (130, 990), (150, 820), emoji("🤦", 140)),              # Attempt 2: 얼굴 감싸기
    ("x4", 1.25, 2.55, (300, 175), (165, 965), (175, 780), words(["I'm", ("RIGHT", RED), "HERE."], 44)),   # Attempt 3: 의자가 말함
]
BUB = []
for c, a, b, sz, tip, cen, cont in BUBBLES:
    im, tipl, _ = bubble(sz[0], sz[1], tip, cen[0], cen[1], cont); BUB.append((T(c, a), T(c, b), im, tipl, tip))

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

# ---- c1: 구석 의자 테두리가 '빛남' — 두꺼운 밝은 노란 선(10px) + 반경 ~40px 주황·노란 빛 번짐 (_build/glow3.py → glow_c1.png)
# 깜빡: 켜짐 100% ↔ 꺼짐 10%, 5번. c1 재생 중(의자는 c1 내내 제자리)
GLOW_T0, GLOW_PER, GLOW_ON, GLOW_N = .05, .4, .26, 4     # c1 시작부터 영상 초
GLOW_XY = (0, 784)                                       # glow_c1.png 왼쪽 위(glow3.py 출력 bbox)
HERE_XY = (165, 800)                                     # "HERE!" — 의자 등받이 바로 위
GLOW = Image.open(os.path.join(WORK, "glow_c1.png")).convert("RGBA")
def glow_alpha(u):                                       # u = c1 시작부터 초
    if u < GLOW_T0 or u > GLOW_T0 + GLOW_PER * GLOW_N: return 0.0
    k, r = divmod(u - GLOW_T0, GLOW_PER)
    if r < GLOW_ON: return min(1.0, .1 + .9 * min(r / .05, (GLOW_ON - r) / .05, 1))
    last = k >= GLOW_N - 1
    return 0.0 if last else .1
def here_text():
    s = 2; f = ImageFont.truetype(FXB, 66 * s); txt = "HERE!"; w = int(f.getlength(txt) + 40 * s); h = 104 * s
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), txt, font=f, fill=(255, 222, 40, 255), anchor="mm", stroke_width=8 * s, stroke_fill=(60, 32, 0, 255))
    return im.resize((w // s, h // s), Image.LANCZOS)
HERE_TXT = here_text()

BANI = ("c2", 1.9, 4.55, (370, 235), (640, 620), (540, 370))                                          # c2: 바니 말풍선 (클립, 시작, 끝, 크기, 꼬리 끝, 칸 가운데)
_im, _tl, _ = bubble(BANI[3][0], BANI[3][1], BANI[4], BANI[5][0], BANI[5][1], words(["Ugh...", "just use", ("THIS.", RED)], 47))
BANI_IMG = (_im, _tl, BANI[4])

# 마지막 1초 "..." (냉장고 흰 면 위라 진한 점 + 흰 테두리)
DOT_X, DOT_Y, DOT_GAP = (680, 600, 38)
def dot():
    s = 3; r = 10 * s; im = Image.new("RGBA", (2 * r + 8 * s, 2 * r + 8 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = im.width / 2
    d.ellipse((c - r - 3 * s, c - r - 3 * s, c + r + 3 * s, c + r + 3 * s), fill=(255, 255, 255, 230)); d.ellipse((c - r, c - r, c + r, c + r), fill=(44, 44, 50, 255))
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)
DOT = dot()

def put(out, im, cx, cy, a=1.0):
    if a <= .004: return
    if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    out.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))


# v7: 바니가 의자로 통을 꺼내는 동안(c3 시작 ~ c4 끝) 누운 루미 머리 위 "!" — 루미 머리는 c3·c4 내내 거의 제자리(1080 기준 머리 꼭대기 y≈1370)
EXCL_XY = (255, 1215)
def excl():
    s = 3; f = ImageFont.truetype(FXB, 230 * s); w, h = 190 * s, 300 * s
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), "!", font=f, fill=(255, 214, 30, 255), anchor="mm", stroke_width=11 * s, stroke_fill=(214, 40, 34, 255))
    d2 = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(d2).text((w / 2, h / 2), "!", font=f, fill=(0, 0, 0, 0), anchor="mm", stroke_width=15 * s, stroke_fill=(255, 255, 255, 255))
    d2.alpha_composite(im); return d2.resize((w // s, h // s), Image.LANCZOS)
EXCL = excl()
def excl_draw(out, t):
    t0, t1 = ST["c3"] + .1, END("c4") - .08
    if not (t0 <= t <= t1): return
    u = (t - t0) / .22; v = (t1 - t) / .12
    k = .4 + .8 * ease(u / .6) if u < .6 else (1.2 - .2 * ease((u - .6) / .4) if u < 1 else 1)
    k *= 1 + .04 * math.sin((t - t0) * 7)                  # 살짝 두근두근
    im = EXCL.resize((max(1, int(EXCL.width * k)), max(1, int(EXCL.height * k))), Image.BILINEAR)
    put(out, im, EXCL_XY[0], EXCL_XY[1] - 10 * ease(min(u, 1)), min(1, ease(u * 2), ease(v)))

def overlay(fr, t):
    out = fr.convert("RGBA")
    for im, c in TAGS:
        t0, t1 = ST[c] + .12, END(c) - .05
        if t0 <= t <= t1: put(out, im, TAG_X + im.width / 2, TAG_Y + 14 * (1 - ease((t - t0) / .2)), min(ease((t - t0) / .15), ease((t1 - t) / .15)))
    for t0, t1, im, tipl, tip in BUB: bub_draw(out, im, tipl, tip, t, t0, t1)
    if ST["c1"] <= t < END("c1"):
        al = glow_alpha(t - ST["c1"])
        if al > 0:
            g = GLOW.copy(); g.putalpha(g.getchannel("A").point(lambda v: int(v * al))); out.alpha_composite(g, GLOW_XY)
            put(out, HERE_TXT, HERE_XY[0], HERE_XY[1], al)
    excl_draw(out, t)
    bub_draw(out, *BANI_IMG, t, T(BANI[0], BANI[1]), T(BANI[0], BANI[2]))
    d0 = TOTAL - .85
    for i in range(3):
        ti = d0 + .05 + i * .18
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

CRICKET_T0 = ST["h"]
SFX_SPEC = [
    ("a1", .45, s_ding(.18, 2350)), ("a1", .7, s_ding(.12, 2640)),                    # 통 발견: 반짝
    ("a2", .4, s_scramble(1.1, .12, .07, 1200, 5000)),                                  # 까치발 → 매달려 득득득
    ("a4", .6, s_climb(.8, .3)),                                                        # 후다닥 기어오름
    ("a4", 1.85, s_squeak(.45, .3, 1300, 650)), ("a4", 1.85, s_whoosh(.45, .1, 1800, 500)), ("a4", 2.35, s_thud(.4, 95, .3)),
    ("x4", .9, s_whoosh(.3, .45, 300, 2800, up=True)), ("x4", 1.12, s_splat()),          # 슈웅 → 철퍼덕
    ("x4", 1.95, s_squeak(.55, .32, 1100, 700)), ("x4", 2.45, s_thud(.4, 85, .35)),
    ("c1", 1.35, s_sigh(.32, 1.1)),                                                      # 하아…
    ("c2", 1.5, s_step(.15)), ("c2", 1.8, s_step(.15)), ("c2", 2.1, s_step(.15)), ("c2", 2.4, s_drag(1.6, .27)),
    ("c3", .1, s_step(.15)), ("c3", .4, s_step(.15)), ("c3", .85, s_thud(.2, 160, .15)), ("c3", 1.3, s_hop(.26)), ("c3", 1.8, s_thud(.3, 150, .2)),
    ("c4", 1.15, s_tak(.35)), ("c4", 1.17, s_squeak(.4, .12, 900, 700)),                 # 통을 잡아 내림
    ("c4", 2.05, s_step(.12)), ("c4", 2.3, s_step(.12)),                                     # 의자 위에서 돌아섬
    ("c5", 1.2, s_thud(.25, 150, .18)), ("c5", 1.6, s_step(.15)), ("c5", 1.9, s_step(.14)), ("c5", 2.2, s_step(.12)), ("c5", 2.5, s_step(.1)), ("c5", 2.8, s_step(.08)), ("c5", 3.1, s_step(.06)),
    ("g", .6, s_step(.12)), ("g", .85, s_step(.12)), ("g", 1.15, s_hop(.24)), ("g", 1.5, s_thud(.25, 150, .18)),
]        # (클립, 원본 초, 소리) — 0.125초 검수 시트에서 본 실제 동작 시각
def audio(path):
    import soundfile as sf
    n = int(TOTAL * SR); fx = np.zeros(n)
    allfx = [(T(c, s), x) for c, s, x in SFX_SPEC] + [(t0 + .02, s_pop(.3)) for t0, *_ in BUB] + [(T(BANI[0], BANI[1]) + .02, s_pop(.3))]
    allfx += [(ST["c1"] + GLOW_T0 + k * GLOW_PER, s_ding(.2, 1975 * (1.0 + .05 * k))) for k in range(GLOW_N)]
    allfx += [(ST["c3"] + .1, s_ding(.35, 2640)), (ST["c3"] + .1, s_pop(.3))]     # v7 "!" 띵!
    for t0, s in allfx:
        i = int(t0 * SR); s = s[:n - i]; fx[i:i + len(s)] += s
    c0 = int(CRICKET_T0 * SR); cr = s_crickets(TOTAL - CRICKET_T0, .13); fx[c0:c0 + len(cr)] += cr[:n - c0]   # 끝 정적: 귀뚜라미
    fx[:int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))
    sf.write(path, np.stack([fx, fx], 1).astype(np.float32), SR, subtype="FLOAT")

def measure(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
    return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])


# ---------------------------------------------------------------- 실행
if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True); os.makedirs(FIN, exist_ok=True)
    print("길이 %.3f초 / 시작:" % TOTAL, {c: round(ST[c], 3) for c in ST})
    b = os.path.join(WORK, "base.mp4")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        if not os.path.exists(b) or (len(sys.argv) > 3 and sys.argv[3] == "rebase"): base()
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
    for _ in range(6):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", f"volume={g2:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000",
                        "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True)
        I, P = measure(out)
        if abs(I - LUFS) < .25: break
        g2 += LUFS - I
    print(f"음량 {I:.1f} LUFS / 최대 {P:.1f} dBTP"); print("done", out)

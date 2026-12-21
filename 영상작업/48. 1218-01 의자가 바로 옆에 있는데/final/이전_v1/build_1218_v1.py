# -*- coding: utf-8 -*-
r"""1218-01 「의자가 바로 옆에 있는데」 조립 (2026-12-18) — 대사 없는 루미·바니 부부꽁트, Wan 2.2 클립 8개
- 클립은 1216·1217처럼 16fps → 32fps 보간 후 30fps로 재생(6.7% 느리게). 컷은 바로 컷, 전환 효과 없음
- 글자: 위쪽 작은 "Attempt 1/2/3", v4에서 의자에 빨간 원(그렸다 지움), v6e 마지막 1초 "..."
- 소리: 효과음 합성 + BGM 3번 driving-ambition(v4에서 살짝 키움, v6 시작에서 뚝) + v6~v6e 귀뚜라미, 최종 -15 LUFS
사용: D:\AI\ComfyUI_windows_portable\python_embeded\python.exe -X utf8 run.py build_1218.py [preview 시각,시각…]"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.join(HERE, "_build"); FIN = os.path.join(HERE, "final")
EP = "1218-01"; W, H, FPS, SR = 1080, 1920, 30, 48000
FB = os.path.join(HERE, "..", "fonts", "Inter-Bold.otf")
BGM = os.path.join(HERE, "mixkit-driving-ambition-32_bgm.mp3")
LUFS = -15.0
K = 32 / 30                                   # 원본 1초 → 영상 1.0667초
# (클립, 원본에서 쓰는 길이 초) — 1218-01_영상선택.txt 구간
CLIPS = [("v1", 4.0), ("v2", 5.0), ("v2e", 2.5), ("v3", 5.0), ("v4", 5.0), ("v5", 4.5), ("v6", 5.0), ("v6e", 4.0)]
NF = {c: round(L * K * FPS) for c, L in CLIPS}
ST = {}; _f = 0
for c, _ in CLIPS: ST[c] = _f / FPS; _f += NF[c]
TOTAL = _f / FPS
def T(c, s): return ST[c] + s * K           # 클립 c의 원본 s초 → 영상 시각

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- 1) 클립 잇기 (보간본 → 1080x1920)
def base():
    out = os.path.join(WORK, "base.mp4")
    ins, f = [], ""
    for i, (c, _) in enumerate(CLIPS):
        src = os.path.join(WORK, f"보간_{c}.mp4")
        if not os.path.exists(src):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, f"{EP}_{c}.mp4"), "-vf",
                            "minterpolate=fps=32:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,setpts=N/30/TB",
                            "-r", "30", "-an", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", src], check=True)
        ins += ["-i", src]
        f += f"[{i}:v]fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={NF[c]},setpts=PTS-STARTPTS,scale={W}:{H}:flags=lanczos,setsar=1[v{i}];"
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
TAGS = [(tag(f"Attempt {n}"), c) for n, c in ((1, "v2"), (2, "v3"), (3, "v4"))]
TAG_Y, TAG_X = 250, 40                     # 위쪽 안전 영역 왼쪽(가운데는 냉장고 위 빨간 통을 가림)

# 의자 빨간 원 — v4 화면 왼쪽 앞 의자 좌판(720 원본 기준 x 0~235, y 560~650 → 1080 기준)
CIRC_C, CIRC_R, CIRC_OY = (185, 925), (170, 112), 600
CIRC_T0, CIRC_DRAW, CIRC_HOLD, CIRC_OUT = 2.45, 0.35, 0.6, 0.2   # v4 원본 초 기준 — 철퍼덕(2.0초) 뒤, 붙어 있는 동안
def circle_img(prog):
    s = 2; im = Image.new("RGBA", (540 * s, 600 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)   # 화면 x 0~540, y 600~1200 칸만(가벼움)
    cx, cy = CIRC_C[0] * s, (CIRC_C[1] - CIRC_OY) * s; rx, ry = CIRC_R[0] * s, CIRC_R[1] * s
    n = 90; end = 1.08 * prog                 # 손으로 그린 느낌: 한 바퀴 조금 넘게, 반지름이 살짝 흔들림
    pts = []
    for i in range(n + 1):
        u = end * i / n; a = -2.2 + 2 * math.pi * u; wob = 1 + .035 * math.sin(3 * a + .7) + .02 * u
        pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a) - 6 * s * u))
    if len(pts) > 1: d.line(pts, fill=(232, 52, 52, 245), width=9 * s, joint="curve")
    for p in (pts[0], pts[-1]): d.ellipse((p[0] - 4.5 * s, p[1] - 4.5 * s, p[0] + 4.5 * s, p[1] + 4.5 * s), fill=(232, 52, 52, 245))
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)
CIRC_FULL = circle_img(1.0)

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
    for im, c in TAGS:
        t0, t1 = ST[c] + .12, ST[c] + NF[c] / FPS - .05
        if t0 <= t <= t1: put(out, im, TAG_X + im.width / 2, TAG_Y + 14 * (1 - ease((t - t0) / .2)), min(ease((t - t0) / .15), ease((t1 - t) / .15)))
    c0 = T("v4", CIRC_T0); c1 = c0 + CIRC_DRAW; c2 = c1 + CIRC_HOLD; c3 = c2 + CIRC_OUT
    if c0 <= t < c1: out.alpha_composite(circle_img(ease((t - c0) / CIRC_DRAW)), (0, CIRC_OY))
    elif c1 <= t < c3:
        a = 1 - ease((t - c2) / CIRC_OUT) if t >= c2 else 1
        im = CIRC_FULL if a >= 1 else CIRC_FULL.copy()
        if a < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        out.alpha_composite(im, (0, CIRC_OY))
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

def s_tak(a=.55):                              # 깡통을 냉장고 위에 '탁'
    x = tt(.18); body = np.sin(2 * np.pi * 520 * x) * np.exp(-x * 40) + .6 * np.sin(2 * np.pi * 1310 * x) * np.exp(-x * 55)
    return norm(att(body + bp(nz(.18), 1500, 6000) * np.exp(-x * 90) * 1.5, .001), a)
def s_thud(a=.6, f0=95, d=.3):                 # 바닥에 '쿵/털썩' (낮은 음 + 짧은 잡음)
    x = tt(d); s = np.sin(2 * np.pi * (f0 * x - f0 * .35 * x ** 2 / d)) * np.exp(-x * 13) + bp(nz(d), 150, 1500) * np.exp(-x * 30) * .7
    return norm(att(s, .002), a)
def s_whoosh(d=.35, a=.4, lo=500, hi=2600, up=False):   # '슝' / 커지는 '슈우웅'
    x = tt(d); n = nz(d); out = np.zeros_like(x); seg = int(.04 * SR)
    for i in range(0, len(x), seg // 2):            # 구간마다 대역을 옮겨 쓸어 올라가는 느낌
        u = i / len(x); c = lo + (hi - lo) * (u if up else math.sin(math.pi * u))
        w = np.hanning(seg)[:len(x) - i] if i + seg > len(x) else np.hanning(seg)
        out[i:i + len(w)] += bp(n[i:i + len(w)], c * .6, c * 1.5) * w
    env = (x / d) ** 2.2 * np.exp(-max(0, 0) * x) if up else np.sin(np.pi * x / d) ** 1.5
    if up: env = env * np.minimum(1, (d - x) / .05)
    return norm(out * env, a)
def s_squeak(d=.9, a=.28, f0=1150, f1=820):     # 털이 냉장고 문에 쓸리는 '끼이익'
    x = tt(d); f = f0 + (f1 - f0) * x / d + 40 * np.sin(2 * np.pi * 7 * x) + np.cumsum(rng.standard_normal(len(x))) * .05
    ph = 2 * np.pi * np.cumsum(f) / SR; s = np.sin(ph) + .45 * np.sin(2 * ph) + .25 * np.sin(3 * ph)
    rough = .6 + .4 * np.abs(np.sin(2 * np.pi * 23 * x + np.sin(2 * np.pi * 3 * x)))
    env = np.minimum(1, x / .04) * np.minimum(1, (d - x) / .12)
    return norm(s * rough * env + bp(nz(d), 2000, 7000) * .08 * env, a)
def s_splat(a=.75):                            # '철퍼덕' — 낮은 쿵 + 물기 있는 잡음
    x = tt(.45); low = np.sin(2 * np.pi * (85 * x - 25 * x ** 2)) * np.exp(-x * 11)
    wet = bp(nz(.45), 300, 3500) * np.exp(-x * 18) * (1 + .6 * np.sin(2 * np.pi * 31 * x)); s = low + wet * .9
    for k in (.03, .07, .12): i = int(k * SR); s[i:i + 600] += bp(nz(600 / SR), 800, 4000) * np.exp(-np.arange(600) / 120) * .5
    return norm(att(s, .001), a)
def s_scramble(d=.7, a=.22):                    # 뒷발 버둥버둥 '타닥타닥'
    o = np.zeros(int(d * SR)); t0 = 0
    while t0 < d - .05:
        x = tt(.035); i = int(t0 * SR); c = bp(nz(.035), 900, 4500) * np.exp(-x * 120); o[i:i + len(c)] += c[:len(o) - i]; t0 += .055 + rng.random() * .03
    return norm(o, a)
def s_hop(a=.3):                               # '폴짝'
    x = tt(.16); f = 330 + 500 * (x / .16) ** .7; return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / .16) ** .8, a)
def s_step(a=.16):                             # 부드러운 발소리
    x = tt(.07); return norm(bp(nz(.07), 200, 1800) * np.exp(-x * 60) + np.sin(2 * np.pi * 140 * x) * np.exp(-x * 50) * .6, a)
def s_crickets(d, a=.05):                       # 귀뚜라미 두 마리(높이·박자 다르게)
    o = np.zeros(int(d * SR))
    for f, per, off in ((4350, .78, .15), (4900, 1.05, .55)):
        t0 = off
        while t0 < d - .2:
            for p in range(3):
                x = tt(.028); i = int((t0 + p * .045) * SR); c = np.sin(2 * np.pi * f * x) * np.sin(np.pi * x / .028) ** 2
                o[i:i + len(c)] += c[:len(o) - i] * (1 if f < 4500 else .7)
            t0 += per * (.9 + .2 * rng.random())
    return o / (np.abs(o).max() + 1e-9) * a

SFX = [  # (영상 시각, 소리) — 시각은 0.125초 간격 프레임으로 확인한 실제 동작
    (T("v1", 2.0), s_tak(.75)),                                         # 통을 냉장고 위에 놓음
    (T("v1", 3.2), s_hop(.22)), (T("v1", 3.75), s_thud(.4, 140, .22)),   # 토끼 의자에서 뛰어내림 → 착지
    (T("v2", 1.55), s_whoosh(.35, .38)),                             # 점프 '슝'
    (T("v2", 2.75), s_thud(.25, 200, .15)), (T("v2", 2.8), s_scramble(.75)),   # 앞발 걸림 + 뒷발 버둥
    (T("v2", 3.6), s_squeak(.85, .28)), (T("v2", 4.5), s_thud(.6)),  # 미끄러짐 '끼이익' → '털썩'
    (T("v3", 2.45), s_whoosh(.4, .4)), (T("v3", 2.8), s_thud(.35, 170, .2)),    # 점프 → 냉장고에 붙음
    (T("v3", 3.05), s_squeak(1.6, .3, 1250, 760)), (T("v3", 4.75), s_thud(.55)),  # 긴 '끼이이익' → 착지
    (T("v4", .75), s_whoosh(1.3, .5, 300, 2800, up=True)),           # 커지는 '슈우웅'
    (T("v4", 2.0), s_splat()),                                       # 철퍼덕
    (T("v4", 3.1), s_squeak(1.5, .32, 1100, 700)), (T("v4", 4.65), s_thud(.6, 85, .35)),
    (T("v5", 2.3), s_hop(.28)), (T("v5", 2.65), s_thud(.3, 150, .2)),   # 바니 폴짝 → 착지
] + [(T("v5", 2.95 + i * .25), s_step(.16 * (1 - i * .15))) for i in range(5)]   # 걸어 나감(점점 작게)

def audio(path):
    import soundfile as sf
    n = int(TOTAL * SR); fx = np.zeros(n)
    for t0, s in SFX:
        i = int(t0 * SR); s = s[:n - i]; fx[i:i + len(s)] += s
    raw = os.path.join(WORK, "bgm.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", BGM, "-t", str(TOTAL + 1), "-ac", "2", "-ar", str(SR), raw], check=True)
    bg, _ = sf.read(raw, dtype="float64"); bg = np.pad(bg, ((0, max(0, n - len(bg))), (0, 0)))[:n]
    cut = int(ST["v6"] * SR)
    bg *= 10 ** (-24 / 20) / (np.sqrt(np.mean(bg[:cut] ** 2)) + 1e-9)          # BGM 평균 -24dBFS(효과음이 위에 오게)
    g = np.ones(n); a0, a1 = int(ST["v4"] * SR), int(ST["v5"] * SR); r = int(.4 * SR)
    g[a0:a1] = 10 ** (3 / 20); g[a0:a0 + r] = np.linspace(1, 10 ** (3 / 20), r); g[a1 - r:a1] = np.linspace(10 ** (3 / 20), 1, r)   # v4 동안 +3dB
    g[:int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR)); f = int(.015 * SR); g[cut - f:cut] *= np.linspace(1, 0, f); g[cut:] = 0   # v6 시작에서 '뚝'
    bg *= g[:, None]
    cr = np.zeros(n); c = s_crickets(TOTAL - ST["v6"] - .35, .13); i = cut + int(.35 * SR); cr[i:i + len(c)] = c[:n - i]
    mono = fx + cr; mix = bg + mono[:, None]
    sf.write(path, mix.astype(np.float32), SR, subtype="FLOAT")

def measure(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
    return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])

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
    for _ in range(5):                         # 키운 뒤 제한기를 거치면 조금 작아지므로 몇 번 맞춤
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", f"volume={g2:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000",
                        "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True)
        I, P = measure(out)
        if abs(I - LUFS) < .25: break
        g2 += LUFS - I
    print(f"음량 {I:.1f} LUFS / 최대 {P:.1f} dBTP"); print("done", out)

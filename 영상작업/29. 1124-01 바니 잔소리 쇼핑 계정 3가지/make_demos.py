# -*- coding: utf-8 -*-
"""make_demos.py — 연출 기법 예시 영상 6종 (demo1~3: 기존 그림 재사용 2026-11-23 / demo4~6: Seedance 클립 2026-11-24)
  demo1 : 바니 잔소리 스킷 — 루미가 잘못하려는 순간 바니가 둘둘 만 종이로 머리를 '퉁'
  demo2 : 지금 방식 vs 새 방식 — 1112-01 첫 11초를 같은 소리로 나란히(왼쪽 원본, 오른쪽 새 편집)
  demo3 : A/B 맞히기 — "누가 털릴까?" 3·2·1 뒤 공개(끝까지 보게 만드는 반전형)
공통 새 편집: 위아래 띠 없이 화면 전체 그림 / 가운데 큰 자막이 단어 단위로 튀어나옴 / 2초 안팎 컷 + 확대 튐 / 컷마다 효과음
사용법(29번 편 폴더):  python3 make_demos.py [demo1 demo2 demo3]
"""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from wm_clean import clean as wm_clean     # Flow 오른쪽 아래 반짝이 표시 지우기(2026-11-24)

HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
OUTD = os.path.join(HERE, "예시영상"); WORK = os.path.join(HERE, "_work"); os.makedirs(OUTD, exist_ok=True); os.makedirs(WORK, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 24, 24000
FXB = os.path.join(UP, "fonts", "Inter-ExtraBold.otf"); FB = os.path.join(UP, "fonts", "Inter-Bold.otf")
YELLOW, TEAL, RED, GREEN = (255, 214, 0), (64, 205, 190), (232, 52, 52), (46, 190, 100)
F = lambda p, s: ImageFont.truetype(p, int(s))
P22 = os.path.join(UP, "22. 1112-01 온라인 쇼핑 계정 지키는 3가지"); P28 = os.path.join(UP, "28. 1120-01 가짜 블랙프라이데이 할인 구별하는 3가지")

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def pop(u): u = max(0.0, min(1.0, u)); return 1 - math.exp(-7 * u) * math.cos(10 * u)

_ic = {}
def load(path):
    if path in _ic: return _ic[path]
    im = wm_clean(Image.open(path).convert("RGB")); s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    _ic[path] = im.crop((x0, y0, x0 + W, y0 + H)); return _ic[path]

def cam(im, z=1.0, cx=0.5, cy=0.5, dx=0, dy=0):
    """z배 확대, (cx,cy) 비율 지점을 가운데로 — 테두리 밖으로 나가지 않게"""
    cw, ch = W / z, H / z
    x0 = min(max(cx * W - cw / 2 - dx / z, 0), W - cw); y0 = min(max(cy * H - ch / 2 - dy / z, 0), H - ch)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))

# ---------------------------------------------------------------- 자막(가운데, 단어 팝)
def parse(text):
    out, acc = [], False
    for w in text.split(" "):
        key, clean = False, ""
        for ch in w:
            if ch == "*": acc = not acc; continue
            clean += ch; key = key or acc
        if clean: out.append((clean, key))
    return out

def kinetic(frame, text, t, dur, y=1180, size=92, col=(255, 255, 255), key=YELLOW, maxw=940):
    """t: 대사 시작 뒤 지난 시간. 단어가 순서대로 튀어나옴(대사 길이에 맞춰 고르게)"""
    if t < 0: return
    words = parse(text); f = F(FXB, size); sp = f.getlength(" ")
    lines, cur, cw = [], [], 0
    for w, k in words:
        ww = f.getlength(w)
        if cur and cw + sp + ww > maxw: lines.append(cur); cur, cw = [], 0
        cur.append((w, k)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    n = len(words); step = max(0.06, min(0.32, dur * 0.8 / max(1, n)))
    lh = int(size * 1.18); top = y - lh * len(lines) / 2; idx = 0
    d = ImageDraw.Draw(frame)
    for li, ln in enumerate(lines):
        tw = sum(f.getlength(w) for w, _ in ln) + sp * (len(ln) - 1); x = (W - tw) / 2
        for w, k in ln:
            u = (t - idx * step) / 0.16; idx += 1
            if u < 0: x += f.getlength(w) + sp; continue
            sc = 0.55 + 0.45 * pop(u)
            fs = F(FXB, size * sc); wx = x + (f.getlength(w) - fs.getlength(w)) / 2; wy = top + li * lh + (size - size * sc) / 2
            d.text((wx, wy), w, font=fs, fill=(key if k else col), stroke_width=max(3, int(10 * sc)), stroke_fill=(0, 0, 0))
            x += f.getlength(w) + sp

def bubble(frame, text, t, x=60, y=330, size=58, maxw=620):
    """루미 생각 말풍선(흰 바탕) — 튀어 오르며 등장"""
    if t < 0: return
    f = F(FXB, size); words = text.split(); lines, cur = [], ""
    for w in words:
        if cur and f.getlength(cur + " " + w) > maxw: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur)
    bw = int(max(f.getlength(l) for l in lines) + 70); bh = int(len(lines) * size * 1.25 + 50)
    im = Image.new("RGBA", (bw + 20, bh + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, bw + 6, bh + 6), radius=40, fill=(0, 0, 0, 255))
    d.rounded_rectangle((0, 0, bw, bh), radius=40, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=6)
    d.polygon([(bw * 0.7, bh - 4), (bw * 0.86, bh + 60), (bw * 0.82, bh - 4)], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
    d.line([(bw * 0.7, bh - 3), (bw * 0.82, bh - 3)], fill=(255, 255, 255, 255), width=8)
    for i, l in enumerate(lines): d.text((35, 22 + i * size * 1.25), l, font=f, fill=(20, 20, 20, 255))
    sc = 0.4 + 0.6 * pop(t / 0.3); im = im.resize((max(2, int(im.width * sc)), max(2, int(im.height * sc))), Image.LANCZOS)
    frame.alpha_composite(im, (int(x + (bw * 0.85) * (1 - sc)), int(y + bh * (1 - sc))))

def tag(frame, text, cx, cy, fill, size=70, rot=0, sc=1.0, alpha=1.0):
    f = F(FXB, size); tw = f.getlength(text); bw, bh = int(tw + size * 0.9), int(size * 1.5)
    im = Image.new("RGBA", (bw + 16, bh + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, bw + 8, bh + 8), radius=bh // 4, fill=fill + (255,), outline=(0, 0, 0, 255), width=7)
    d.text(((bw + 16 - tw) / 2, (bh + 16 - size * 1.2) / 2), text, font=f, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if sc != 1: im = im.resize((max(2, int(im.width * sc)), max(2, int(im.height * sc))), Image.LANCZOS)
    if alpha < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

# ---------------------------------------------------------------- 바니 잘라내기 + 둘둘 만 종이
_bani = None
def bani_cut():
    """캐릭터 시트 옆모습(왼쪽을 봄)만 잘라 흰 바탕을 지움"""
    global _bani
    if _bani: return _bani
    sh = Image.open(os.path.join(UP, "캐릭터시트", "LUMIVANI_bani_sheet.png")).convert("RGB")
    s = sh.width / 2048; c = sh.crop((int(740 * s), int(190 * s), int(1340 * s), int(2010 * s)))
    a = np.asarray(c, np.float32); dist = np.sqrt(((255 - a) ** 2).sum(2))
    m = (dist > 26).astype(np.uint8) * 255
    import cv2
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0).astype(np.uint8))
    big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); m = np.where(lab == big, 255, 0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); hole = m.copy()
    ff = np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8); cv2.floodFill(hole, ff, (0, 0), 255); m = m | (255 - hole)
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.2)
    rgba = c.convert("RGBA"); rgba.putalpha(Image.fromarray(m)); _bani = rgba; return rgba

BANI_PAW = (0.41, 0.525)                      # 옆모습 시트에서 앞발 위치(잘라낸 그림 기준 비율)
def put_bani(frame, paw, hgt, ang, L=420):
    """paw = 앞발이 올 화면 좌표, hgt = 바니 키, ang = 종이 각도(0 = 왼쪽 수평, +는 아래로 내려침). 종이 끝 좌표를 돌려줌"""
    b = bani_cut().transpose(Image.FLIP_LEFT_RIGHT); s = hgt / b.height; bi = b.resize((int(b.width * s), hgt), Image.LANCZOS)   # 오른쪽을 보게 뒤집음
    frame.alpha_composite(bi, (int(paw[0] - bi.width * (1 - BANI_PAW[0])), int(paw[1] - hgt * BANI_PAW[1])))
    a = math.radians(ang); end = (paw[0] + L * math.cos(a), paw[1] + L * math.sin(a))
    d = ImageDraw.Draw(frame)
    d.line([paw, end], fill=(30, 30, 30), width=84); d.line([paw, end], fill=(236, 232, 220), width=70)
    for k in range(1, 6):
        u = k / 6; x, y = paw[0] + (end[0] - paw[0]) * u, paw[1] + (end[1] - paw[1]) * u
        nx, ny = -math.sin(a) * 28, math.cos(a) * 28
        d.line([(x + nx, y + ny), (x - nx, y - ny)], fill=(150, 150, 150), width=5)
    d.ellipse((end[0] - 36, end[1] - 36, end[0] + 36, end[1] + 36), fill=(205, 200, 188), outline=(30, 30, 30), width=6)
    d.ellipse((paw[0] - 30, paw[1] - 30, paw[0] + 30, paw[1] + 30), fill=(238, 228, 210), outline=(120, 110, 95), width=3)   # 종이를 쥔 앞발
    return end

def stars(frame, cx, cy, t, r=150, n=5):
    d = ImageDraw.Draw(frame)
    for k in range(n):
        a = t * 4.5 + k * 2 * math.pi / n; x = cx + r * math.cos(a); y = cy + r * 0.32 * math.sin(a)
        pts = [(x + 26 * math.cos(math.radians(90 + 72 * j)) * (1 if j % 2 == 0 else 1), y - 26 * math.sin(math.radians(90 + 72 * j))) for j in range(5)]
        sp = []
        for j in range(10):
            rr = 30 if j % 2 == 0 else 13; aa = math.radians(90 + 36 * j); sp.append((x + rr * math.cos(aa), y - rr * math.sin(aa)))
        d.polygon(sp, fill=YELLOW, outline=(0, 0, 0))

def burst(frame, cx, cy, u):
    if not (0 <= u < 1): return
    d = ImageDraw.Draw(frame); k = ease(u)
    for j in range(10):
        a = math.radians(j * 36 + 8); r0 = 60 + 120 * k; r1 = r0 + 90 * (1 - k)
        d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], fill=(255, 255, 255), width=14)

def flash(frame, a):
    if a <= 0: return frame
    return Image.blend(frame.convert("RGB"), Image.new("RGB", (W, H), (255, 255, 255)), a).convert("RGBA")

# ---------------------------------------------------------------- 소리
def tone(f0, d, decay, amp, f1=None):
    t = np.arange(int(SR * d)) / SR; f = f0 if f1 is None else f0 + (f1 - f0) * t / d
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * decay) * amp).astype(np.float32)
rng = np.random.default_rng(5)
def noise(d, decay, amp): t = np.arange(int(SR * d)) / SR; return (rng.standard_normal(len(t)) * np.exp(-t * decay) * amp).astype(np.float32)
def sfx(kind):
    if kind == "bonk": return np.concatenate([tone(180, 0.35, 9, 0.8, 70) + noise(0.35, 60, 0.35)[:int(SR * 0.35)], tone(520, 0.45, 5, 0.25, 900)])
    if kind == "whoosh":
        x = noise(0.3, 0, 0.35); t = np.arange(len(x)) / SR; return (x * np.sin(np.pi * t / 0.3) ** 2).astype(np.float32)
    if kind == "pop": return tone(700, 0.12, 30, 0.35, 1100)
    if kind == "type": return np.concatenate([noise(0.03, 200, 0.25), np.zeros(int(SR * 0.06), np.float32)] * 6)
    if kind == "tick": return tone(1500, 0.06, 60, 0.3)
    if kind == "buzz": t = np.arange(int(SR * 0.5)) / SR; return (np.sign(np.sin(2 * np.pi * 110 * t)) * 0.22 * np.exp(-t * 3)).astype(np.float32)
    if kind == "ding": return tone(1320, 0.6, 5, 0.3) + tone(1980, 0.6, 7, 0.15)
    if kind == "hit": return tone(90, 0.4, 8, 0.7, 50) + noise(0.4, 40, 0.25)
    return np.zeros(1, np.float32)

_k = None
def say(text, name, voice="bani", speed=1.0):
    p = os.path.join(WORK, f"{name}.wav")
    if not os.path.exists(p):
        global _k
        if _k is None:
            from kokoro_onnx import Kokoro
            _k = Kokoro(os.path.join(UP, "kokoro", "kokoro-v1.0.onnx"), os.path.join(UP, "kokoro", "voices-v1.0.bin"))
        st = _k.get_voice_style("af_heart") * 0.5 + _k.get_voice_style("af_bella") * 0.5
        s, sr = _k.create(text.replace("*", ""), voice=st, speed=speed, lang="en-us"); sf.write(p, s, sr)
    s, sr = sf.read(p, dtype="float32"); idx = np.where(np.abs(s) > 0.01)[0]; s = s[max(0, idx[0] - 600): idx[-1] + 1500]
    return s

def mix(total, events):
    tr = np.zeros(int(SR * (total + 0.5)), np.float32)
    for t0, x, g in events:
        i = int(t0 * SR); x = x[:len(tr) - i] * g; tr[i:i + len(x)] += x
    return np.clip(tr, -0.98, 0.98)

def encode(name, total, draw, audio, bgm=None):
    raw = os.path.join(WORK, f"{name}_v.mp4"); wav = os.path.join(WORK, f"{name}.wav"); out = os.path.join(OUTD, f"{name}.mp4")
    sf.write(wav, audio, SR)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", raw], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)): p.stdin.write(draw(i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    if bgm:
        fc = f"[1:a]aresample=48000[n];[2:a]aresample=48000,atrim=0:{total},volume=-26dB,afade=t=out:st={total - 1}:d=1[b];[n][b]amix=inputs=2:normalize=0:duration=first[a]"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", wav, "-i", bgm, "-filter_complex", fc, "-map", "0:v", "-map", "[a]"]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", wav, "-map", "0:v", "-map", "1:a"]
    subprocess.run(cmd + ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("OK", out)

BGM = os.path.join(HERE, "mixkit-bridge-n-98-621_bgm.mp3")

# ================================================================ demo1 바니 잔소리 스킷
def demo1():
    A = load(os.path.join(P28, "1120-01_s2b.jpg")); B = load(os.path.join(P28, "1120-01_s2c_bl.jpg")); C = load(os.path.join(P28, "1120-01_s2c.jpg"))
    HEAD = (0.565 * W, 0.40 * H); CX, CY = 0.50, 0.45                    # 루미 머리 윗부분(화면 좌표, 확대 전)
    l1 = say("Same password for every store? *Seriously?!*", "d1_l1"); l2 = say("One leak opens *every store.*", "d1_l2"); l3 = say("Use a *different one* for each.", "d1_l3")
    T_IN, T_HIT = 1.25, 1.62
    t1 = 1.80; t2 = t1 + len(l1) / SR + 0.25; t3 = t2 + len(l2) / SR + 0.25; total = t3 + len(l3) / SR + 0.6
    lines = [(t1, len(l1) / SR, "Same password for every store? *Seriously?!*"), (t2, len(l2) / SR, "One leak opens *every store.*"), (t3, len(l3) / SR, "Use a *different one* for each.")]
    def draw(t):
        if t < t2 - 0.05:                                     # 장면 1: 타자 치는 루미 → 퉁
            z = 1.0 + 0.05 * ease(t / T_HIT); dx = dy = 0
            if t >= T_HIT:
                z = 1.18 - 0.04 * ease((t - T_HIT) / 1.0); k = max(0, 1 - (t - T_HIT) / 0.35)
                dx = 26 * k * math.sin((t - T_HIT) * 90); dy = 18 * k * math.cos((t - T_HIT) * 70)
            fr = cam(A, z, CX, CY, dx, dy).convert("RGBA")
            hx = W / 2 + (HEAD[0] - CX * W) * z + dx; hy = H / 2 + (HEAD[1] - CY * H) * z + dy
            if t < T_HIT: bubble(fr, "Same password for every store. Easy!", t - 0.10, x=420, y=200)
            if t >= T_IN:                                     # 바니가 오른쪽에서 쑥 들어와 종이를 내리침
                u = ease((t - T_IN) / 0.22); L = 420; ah = math.radians(30)
                paw = (hx - L * math.cos(ah) - 420 * (1 - u), hy - L * math.sin(ah))
                sw = (t - (T_HIT - 0.16)) / 0.16
                ang = -60 if sw < 0 else (-60 + 90 * ease(sw) if sw < 1 else 30 - 25 * ease((t - T_HIT) / 0.5))
                put_bani(fr, paw, 1000, ang, L)
            if T_HIT <= t:
                burst(fr, hx, hy - 30, (t - T_HIT) / 0.25)
                stars(fr, hx, hy - 60, t, r=140)
                tag(fr, "BONK!", hx + 200, hy - 260, RED, size=96, rot=12, sc=0.5 + 0.5 * pop((t - T_HIT) / 0.3), alpha=1 - ease((t - T_HIT - 0.9) / 0.2))
                fr = flash(fr, max(0, 0.85 - (t - T_HIT) / 0.08))
        elif t < t3 - 0.05:                                   # 장면 2: 눈 질끈(아야) 가까이
            u = t - t2; fr = cam(B, 1.55 + 0.06 * ease(u / 2), 0.50, 0.42).convert("RGBA")
            stars(fr, W * 0.5 + 40, H * 0.30, t, r=230, n=4)
            if u < 0.12: fr = cam(B, 1.75, 0.5, 0.42).convert("RGBA")       # 확대 튐
        else:                                                 # 장면 3: 다시 자판 — 고쳐 침
            u = t - t3; fr = cam(C if u > 1.0 else A, 1.25 - 0.08 * ease(u / 2), 0.50, 0.48).convert("RGBA")
            if u > 1.0: tag(fr, "ONE PASSWORD PER STORE", W / 2, 430, GREEN, size=58, sc=0.5 + 0.5 * pop((u - 1.0) / 0.3))
        for (s0, d, txt) in lines:
            if s0 <= t < s0 + d + 0.25: kinetic(fr, txt, t - s0, d, y=1260)
        return fr
    ev = [(0.15, sfx("type"), 1.0), (0.10, sfx("pop"), 0.8), (T_IN, sfx("whoosh"), 1.0), (T_HIT, sfx("bonk"), 1.0),
          (t1, l1, 1.0), (t2, l2, 1.0), (t2, sfx("pop"), 0.6), (t3, sfx("whoosh"), 0.6), (t3, l3, 1.0), (t3 + 1.0, sfx("ding"), 0.8)]
    encode("demo1_바니잔소리스킷", total, draw, mix(total, ev), BGM)

# ================================================================ demo2 지금 방식 vs 새 방식 (같은 소리)
def demo2():
    src = os.path.join(P22, "1112-01_final.mp4"); TOT = 11.1
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-t", str(TOT), "-vf", f"fps={FPS},scale=500:888", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    old = np.frombuffer(raw, np.uint8).reshape(-1, 888, 500, 3)
    aw = os.path.join(WORK, "d2_audio.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-t", str(TOT), "-ac", "1", "-ar", str(SR), aw], check=True)
    aud, _ = sf.read(aw, dtype="float32")
    I = {n: load(os.path.join(P22, f"1112-01_{n}.jpg")) for n in ("hcu", "hcub", "s1a", "s1b", "s1c")}
    LN = [(0.15, 1.7, "Someone is shopping with *your account.*"), (2.15, 1.33, "Lock these *three things.*"), (3.78, 1.9, "One. Turn on *two-step login.*"),
          (5.99, 2.87, "It asks for a *second step,* like a code sent to you."), (9.16, 1.87, "Now a password alone is *not enough.*")]
    # 새 편집: 2초 안팎마다 컷 또는 확대 점프
    SH = [(0.0, 0.9, "hcu", 1.00, 0.55, 0.45), (0.9, 2.1, "hcu", 1.45, 0.42, 0.40), (2.1, 3.7, "hcub", 1.15, 0.5, 0.45), (3.7, 5.2, "s1a", 1.0, 0.5, 0.5),
          (5.2, 6.6, "s1b", 1.35, 0.45, 0.42), (6.6, 8.0, "s1b", 1.0, 0.5, 0.5), (8.0, 9.3, "s1c", 1.5, 0.45, 0.42), (9.3, 11.1, "s1c", 1.05, 0.5, 0.5)]
    def new_frame(t):
        a0, a1, n, z, cx, cy = next(s for s in SH if s[0] <= t < s[1] or s is SH[-1])
        k = (t - a0); zz = z * (1 + 0.03 * k) * (1 + 0.05 * max(0, 1 - k / 0.12))
        fr = cam(I[n], zz, cx, cy).convert("RGBA")
        if n in ("hcu", "hcub") and t < 3.7 and int(t * 12) % 2 == 0 and t < 0.5: fr = flash(fr, 0.15)
        if t >= 3.7: tag(fr, "1 / 3", W / 2, 300, (20, 20, 20), size=64)
        for (s0, d, txt) in LN:
            if s0 <= t < s0 + d + 0.3: kinetic(fr, txt, t - s0, d, y=1250, size=96)
        return fr
    hdr = F(FXB, 44); sub = F(FB, 30)
    def draw(t):
        can = Image.new("RGBA", (W, H), (14, 14, 16, 255)); d = ImageDraw.Draw(can)
        d.text((W / 2 - hdr.getlength("SAME AUDIO, NEW EDIT") / 2, 230), "SAME AUDIO, NEW EDIT", font=hdr, fill=YELLOW)
        i = min(len(old) - 1, int(t * FPS)); can.paste(Image.fromarray(old[i]), (20, 420))
        nf = new_frame(t).convert("RGB").resize((500, 888), Image.LANCZOS); can.paste(nf, (560, 420))
        for x, s in ((270, "CURRENT"), (810, "NEW")):
            fk = F(FXB, 52)
            d.text((x - fk.getlength(s) / 2, 340), s, font=fk, fill=(255, 255, 255))
        d.text((W / 2 - sub.getlength("1112-01 first 11 seconds") / 2, 1340), "1112-01 first 11 seconds", font=sub, fill=(170, 170, 170))
        return can
    ev = [(0.0, aud, 1.0)] + [(s[0], sfx("whoosh"), 0.25) for s in SH[1:]]
    encode("demo2_지금방식_vs_새방식", TOT, draw, mix(TOT, ev))

# ================================================================ demo3 A/B 맞히기
def demo3():
    A = load(os.path.join(P22, "1112-01_s3a.jpg")); B = load(os.path.join(P28, "1120-01_s2b.jpg"))
    q = say("Which one gets *hacked?*", "d3_q"); r1 = say("*A.* It tapped a deal link in a text.", "d3_r1"); r2 = say("Type the store's address *yourself.*", "d3_r2")
    tq = 0.2; T_REV = 4.4; tr1 = T_REV + 0.3; tr2 = tr1 + len(r1) / SR + 0.25; total = tr2 + len(r2) / SR + 1.4
    half = H // 2
    def pane(im, cy, z=1.0):
        c = cam(im, 1.0 * z, 0.55, cy); return c.crop((0, int(H * 0.25), W, int(H * 0.25) + half))
    def draw(t):
        fr = Image.new("RGBA", (W, H))
        za = 1 + 0.02 * t
        a = pane(A, 0.5, za); b = pane(B, 0.5, za)
        if t >= T_REV:
            g = np.asarray(a.convert("L").convert("RGB"), np.float32) * 0.6 + np.array([90, 0, 0], np.float32)
            k = ease((t - T_REV) / 0.2); a = Image.fromarray((np.asarray(a, np.float32) * (1 - k) + g * k).clip(0, 255).astype(np.uint8))
            if t - T_REV < 0.3: a = a.transform(a.size, Image.AFFINE, (1, 0, 18 * math.sin(t * 90), 0, 1, 0))
        fr.paste(a.convert("RGBA"), (0, 0)); fr.paste(b.convert("RGBA"), (0, half))
        d = ImageDraw.Draw(fr); d.rectangle((0, half - 6, W, half + 6), fill=(0, 0, 0))
        tag(fr, "A", 90, 110, (30, 30, 30), size=70); tag(fr, "B", 90, half + 110, (30, 30, 30), size=70)
        tag(fr, "taps the deal link", W / 2 + 60, 110, (60, 60, 60), size=44); tag(fr, "types the address", W / 2 + 60, half + 110, (60, 60, 60), size=44)
        if tq <= t < T_REV: kinetic(fr, "Which one gets *hacked?*", t - tq, len(q) / SR, y=half, size=96)
        for k, n in enumerate((3, 2, 1)):
            s0 = 1.6 + k * 0.9
            if s0 <= t < s0 + 0.9: tag(fr, str(n), W - 130, half, RED, size=110, sc=0.6 + 0.4 * pop((t - s0) / 0.25))
        if t >= T_REV:
            tag(fr, "HACKED", W / 2, half * 0.55, RED, size=120, rot=-8, sc=0.5 + 0.5 * pop((t - T_REV) / 0.3))
            tag(fr, "SAFE", W * 0.27, half * 1.62, GREEN, size=110, rot=6, sc=0.5 + 0.5 * pop((t - T_REV - 0.25) / 0.3))
        for (s0, dd, txt) in ((tr1, len(r1) / SR, "*A.* It tapped a deal link in a text."), (tr2, len(r2) / SR, "Type the store's address *yourself.*")):
            if s0 <= t < s0 + dd + 0.3: kinetic(fr, txt, t - s0, dd, y=half, size=84)
        if t >= tr2 + len(r2) / SR + 0.2: tag(fr, "Did you guess right? Comment A or B", W / 2, half, (20, 20, 20), size=48)
        return fr
    ev = [(tq, q, 1.0)] + [(1.6 + k * 0.9, sfx("tick"), 1.0) for k in range(3)] + [(T_REV, sfx("buzz"), 1.0), (T_REV + 0.25, sfx("ding"), 0.8), (tr1, r1, 1.0), (tr2, r2, 1.0)]
    encode("demo3_AB맞히기_반전형", total, draw, mix(total, ev), BGM)

# ================================================================ demo4~6 — Seedance 클립 기법 (2026-11-24)
#  Seedance 2.5 Flash, 5초·9:16·720p 클립(Seedance_클립 폴더) 위에 가운데 큰 자막·바니 목소리·효과음·BGM을 얹음
#  클립 소리는 쓰지 않음. 마지막 장면은 대사가 끝날 때까지 멈춰 둠(천천히 확대)
SDIR = os.path.join(HERE, "Seedance_클립")

class ClipReader:
    """Seedance 클립을 1080x1920·24fps 프레임으로 차례대로 읽기(끝나면 마지막 프레임 유지)"""
    def __init__(self, path):
        cp = path.replace("_seedance.mp4", "_seedance_clean.mp4")              # 반짝이 표시를 지운 클립이 있으면 그것을 씀
        if os.path.exists(cp): path = cp
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos",
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.i, self.last, self.done = -1, None, False
    def get(self, n):
        while self.i < n and not self.done:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: self.done = True; break
            self.last = Image.fromarray(np.frombuffer(buf, np.uint8).reshape(H, W, 3)); self.i += 1
        return self.last, self.done or n > self.i

def _sum(*xs):
    n = max(len(x) for x in xs); out = np.zeros(n, np.float32)
    for x in xs: out[:len(x)] += x
    return out

def sfx2(kind):
    if kind == "crack":
        x = noise(0.45, 14, 0.5); t = np.arange(len(x)) / SR
        return _sum(x * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * t) ** 2), tone(2600, 0.3, 18, 0.15), tone(120, 0.5, 6, 0.4, 60))
    if kind == "rumble":
        t = np.arange(int(SR * 1.6)) / SR
        return _sum((np.sin(2 * np.pi * 48 * t) * 0.35 * np.minimum(1, t / 0.4) * np.exp(-t * 0.8)).astype(np.float32), noise(1.6, 2, 0.06))
    if kind == "rush":
        x = noise(1.0, 0, 0.45); t = np.arange(len(x)) / SR
        return _sum((x * np.sin(np.pi * t) ** 3).astype(np.float32), tone(200, 1.0, 1, 0.12, 900))
    if kind == "reel": return np.concatenate([tone(500 + 90 * k, 0.04, 30, 0.22) for k in range(9)] + [tone(300, 0.3, 8, 0.4, 1200)])
    if kind == "bubble": return np.concatenate([tone(600 + 300 * (k % 3), 0.07, 35, 0.12) for k in range(5)])
    return sfx(kind)

def seedance_demo(name, clip, bubbles, lines, tags, events, extra_sfx, hold_zoom=1.05, darken_end=False):
    """bubbles: [(시작, 끝, 글)] 루미 생각 말풍선 / lines: [(시작, 글)] 바니 대사 / tags: [(시작, 글, 색, x, y, 각도)]"""
    voiced = [(t0, txt, say(txt, f"{name}_l{i}")) for i, (t0, txt) in enumerate(lines)]
    clip_len = 5.0
    total = max(clip_len, max(t0 + len(s) / SR for t0, _, s in voiced) + 0.7)
    rd = ClipReader(os.path.join(SDIR, clip))
    def draw(t):
        fr, ended = rd.get(int(t * FPS))
        fr = fr.copy()
        if t > clip_len - 0.05:                               # 클립이 끝난 뒤: 마지막 장면을 천천히 확대하며 유지
            k = ease((t - clip_len) / max(0.1, total - clip_len)); z = 1 + (hold_zoom - 1) * k
            fr = cam(fr, z, 0.5, 0.45)
        fr = fr.convert("RGBA")
        for (a, b, txt) in bubbles:
            if a <= t < b: bubble(fr, txt, t - a, x=60, y=230)
        for (a, txt, col, x, y, rot) in tags:
            if t >= a: tag(fr, txt, x, y, col, size=92, rot=rot, sc=0.5 + 0.5 * pop((t - a) / 0.3), alpha=1 - ease((t - a - 1.2) / 0.25))
        for ev in events:
            if ev[0] == "flash": fr = flash(fr, max(0, 0.7 - (t - ev[1]) / 0.08) if t >= ev[1] else 0)
            if ev[0] == "burst": burst(fr, ev[2], ev[3], (t - ev[1]) / 0.25)
        for (t0, txt, s) in voiced:
            d = len(s) / SR
            if t0 <= t < t0 + d + 0.35: kinetic(fr, txt, t - t0, d, y=1300)
        return fr
    ev = [(t0, s, 1.0) for t0, _, s in voiced] + [(t0, sfx2(k), g) for t0, k, g in extra_sfx]
    encode(name, total, draw, mix(total, ev), BGM)

def demo4():   # Seedance 꽁트 훅: 바니가 실제로 들어와 '퉁'
    seedance_demo("demo4_시댄스_꽁트훅", "d4_꽁트훅_seedance.mp4",
                  bubbles=[(0.15, 2.2, "Same password for every store. Easy!")],
                  lines=[(3.05, "Same password? *Seriously?!*"), (4.75, "One leak opens *every store.*")],
                  tags=[(2.85, "BONK!", RED, 760, 520, 12)],
                  events=[("flash", 2.85), ("burst", 2.85, 560, 760)],
                  extra_sfx=[(0.2, "type", 1.0), (0.15, "pop", 0.7), (1.4, "whoosh", 0.8), (2.85, "bonk", 1.0)])

def demo5():   # Seedance 변신형 훅: 멀쩡한 화면이 검은 연기로
    seedance_demo("demo5_시댄스_변신훅", "d5_변신훅_seedance.mp4",
                  bubbles=[(0.1, 1.0, "Password only. I'm safe!")],
                  lines=[(1.25, "No *two-step login?*"), (3.1, "Then a password is *all he needs.*")],
                  tags=[],
                  events=[("flash", 1.05)],
                  extra_sfx=[(1.0, "crack", 1.0), (1.6, "rumble", 0.9), (3.6, "whoosh", 0.7)])

def demo6():   # Seedance 카메라 돌진: 휴대전화 화면 속으로
    seedance_demo("demo6_시댄스_돌진훅", "d6_돌진훅_seedance.mp4",
                  bubbles=[(0.1, 1.1, "90% off? Tap it!")],
                  lines=[(1.9, "That deal link is *bait.*"), (3.9, "Type the store's address *yourself.*")],
                  tags=[],
                  events=[],
                  extra_sfx=[(1.0, "rush", 1.0), (2.7, "bubble", 0.8), (3.75, "reel", 1.0)])

if __name__ == "__main__":
    for k in (sys.argv[1:] or ["demo1", "demo2", "demo3", "demo4", "demo5", "demo6"]): globals()[k]()

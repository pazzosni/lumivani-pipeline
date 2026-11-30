# -*- coding: utf-8 -*-
"""
build_1021.py — LUMIVANI 숏폼 1021-01 「와이파이가 느릴 때 해야 할 3가지 — 고양이 버전」 조립 스크립트
(build_1019.py 기반 — 레이아웃·바니 립싱크·자막·배지·오디오 규칙 동일)

오너 방식: 이미지 6장(팁마다 시작·끝 2장) → Flow 영상 3개(v1·v2 10초, v3 8초)를 자르지 않고 그대로 이어 재생
  v1 0~10초  : 훅(0~3초, 태블릿 보며 찡그림) + STEP 1 재시작(플러그 뽑고 기다렸다 다시 꽂기)
  v2 10~20초 : STEP 2 공유기를 칸에서 꺼내 벽 선반 위로
  v3 20~28초 : STEP 3 노트북·게임기 끄기 → 태블릿 보고 손 흔들기(마무리)
  v3 끝 화면 : 마지막 두 대사가 끝날 때까지 끝 화면을 천천히 확대하며 유지(약 1.8초)
  STEP이 바뀔 때만 0.25초 휩(가로 밀기 + 모션 블러)

화면 (1080x1920)
  제목 바 0~280  : WHAT A CAT CHECKS / WHEN WI-FI IS SLOW(노랑)
  영상    280~1438 : Flow 영상(720x1280 → 1080x1920 확대 후 y=315부터 세로 1158 — 벽 선반·쿠션까지 들어감)
  자막 띠 1438~1608 : 왼쪽 정렬(폭 720), 최대 2줄, 핵심어 청록
  로고    1608~1920 : LUMIVANI_background.png
  바니    : 초록 배경 클립 크로마키, 오른쪽 아래, 소리에 맞춰 입 움직임(lipsync.py) / 마지막 4.2초는 손 흔들기(B3)
  그래픽  : STEP 배지, STEP 1 기다리는 동안 30 SEC 원형 타이머, STEP 3 기기가 꺼질 때 ⏸ 표시, 끝 약 4초 요약 목록(번호·체크)

오디오: 바니 목소리 = Kokoro af_heart, 속도 1.05, +3반음 / BGM Driving Ambition 나레이션보다 12dB 낮게, 끝 1.5초 페이드아웃

사용법 (편 폴더에서, Git Bash):
  python build_1021.py                        → 1021-01_final.mp4
  PREVIEW="1.0,6.5,21.5" python build_1021.py → preview 폴더에 그 시점 PNG만
  python build_1021.py audio                  → 영상은 그대로, 소리만 다시 섞음
필요한 파일: 1021-01_v1·v2·v3·b1·b3 .mp4, lipsync.py, LUMIVANI_background.png, *bgm.mp3 (이 폴더 또는 바로 위 영상작업 폴더)
            Inter 폰트(영상작업\\fonts), Kokoro 모델(영상작업\\kokoro)
"""
import os, sys, glob, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(errors="replace")
    except Exception: pass
AUDIO_ONLY = len(sys.argv) > 1 and sys.argv[1].lower() == "audio"
PREVIEW = os.environ.get("PREVIEW")
EP = "1021-01"
OUT = os.path.join(HERE, f"{EP}_final.mp4")
WORK = os.path.join(HERE, "_build")
os.makedirs(WORK, exist_ok=True)
RAW = os.path.join(WORK, "video_noaudio.mp4")
NARR_WAV = os.path.join(WORK, "narration.wav")

W, H, FPS = 1080, 1920, 24          # Flow 영상이 24fps → 출력도 24fps(프레임 중복·누락 없음)
TOP, AREA_H = 280, 1158
SUB_TOP, SUB_BOT = TOP + AREA_H, 1608
CROP_Y = 315                        # 1080x1920으로 키운 원본에서 잘라 쓸 윗변
TITLE = [("WHAT A CAT CHECKS", False), ("WHEN WI-FI IS SLOW", True)]
TEAL = (64, 205, 190)
YELLOW = (255, 214, 0)

# ---------------- 파일 찾기 ----------------
def find_file(*names, dirs=None):
    dirs = dirs or [HERE, UP, os.path.join(UP, "fonts"), os.path.join(UP, "kokoro"),
                    os.path.join(HERE, "fonts"), os.path.join(HERE, "kokoro")]
    for n in names:
        for d in dirs:
            p = os.path.join(d, n)
            if os.path.exists(p): return p
    return None

def clip(name):
    p = find_file(f"{EP}_{name}.mp4", dirs=[HERE])
    if not p: raise FileNotFoundError(f"{EP}_{name}.mp4 없음")
    return p

def _font_path(name):
    p = find_file(name, dirs=[HERE, os.path.join(HERE, "fonts"), os.path.join(UP, "fonts"), UP,
                              "/usr/share/fonts/opentype/inter",
                              os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"), r"C:\Windows\Fonts"])
    if not p: raise FileNotFoundError(f"{name} 폰트 없음 — 영상작업\\fonts에 넣으세요")
    return p
FONT_B, FONT_XB = _font_path("Inter-Bold.otf"), _font_path("Inter-ExtraBold.otf")
def font(p, s): return ImageFont.truetype(p, s)

# ---------------- 장면 ----------------
# 영상 3개는 자르지 않고 그대로 이어 재생. 장면은 '같은 영상 안의 구간'이라 hook→s1은 끊김 없이 이어짐.
VID_LEN = {"v1": 10.0, "v2": 10.0, "v3": 8.0}
SCENES = [
    dict(id="hook", src="v1", a=0.0,  b=3.0,  badge=None, trans=None),
    dict(id="s1",   src="v1", a=3.0,  b=10.0, badge=1,    trans="cut"),
    dict(id="s2",   src="v2", a=0.0,  b=10.0, badge=2,    trans="whip"),
    dict(id="s3",   src="v3", a=0.0,  b=5.0,  badge=3,    trans="whip"),
    dict(id="end",  src="v3", a=5.0,  b=8.0,  badge=None, trans="cut", hold=True),
]
# 대사: (장면, 원하는 시작 시각(전체 기준 초), 문장) — 앞 대사가 안 끝났으면 GAP 뒤로 밀림
LINES = [
    ("hook", 0.20,  "Wi-Fi too slow?"),
    ("hook", 1.50,  "Watch Lumi fix it in *3 steps!*"),
    ("s1",   3.80,  "Step one. *Restart* your router."),
    ("s1",   5.80,  "Unplug it for *30 seconds*, then plug it back in."),     # v1 5~7.6초: 플러그 들고 기다림
    ("s2",   10.25, "Step two. Move it *out of the cabinet.*"),              # v2 0~3초: 칸에서 꺼냄
    ("s2",   15.30, "Put it *up high*, near the *middle* of your home."),     # v2 5.5~7.5초: 선반 위에 올림
    ("s3",   20.15, "Step three. *Pause* other devices."),                    # v3 1초 노트북, 2초 게임기 꺼짐
    ("s3",   22.40, "Stop big *downloads* and *streams* you don't need."),
    ("end",  25.10, "Try these 3 before you *call your provider!*"),
    ("end",  0.0,   "*Save this* for later."),
]
GAP = 0.30
TAIL = 0.85                  # 마지막 대사 뒤 여운
WHIP = 0.25
HOLD_ZOOM = 1.04             # 끝 화면 유지 구간에서 천천히 다가감
SUMMARY = ["Restart your router", "Move it out and up high", "Pause other devices"]
SUM_START = 25.0             # 요약 목록 등장(엔딩 첫 대사와 함께)
TIMER = (5.0, 7.6)           # 30 SEC 타이머(플러그 뽑고 기다리는 구간, 전체 기준 초)
PAUSE_MARKS = [(21.05, (330, 455)), (22.05, (900, 500))]   # (등장 시각, 영상 영역 좌표) 노트북 화면 / 게임기 위

# ---------------- 나레이션 (바니 목소리) ----------------
VOICE, SPEED, PITCH_ST = "af_heart", 1.05, 3
def plain(t): return t.replace("*", "")

def tts_all():
    import soundfile as sf
    ndir = os.path.join(WORK, "narr"); os.makedirs(ndir, exist_ok=True)
    k = None
    out = {}
    for i, (_, _, line) in enumerate(LINES):
        p = os.path.join(ndir, f"l{i}.wav")
        if not os.path.exists(p) or not (PREVIEW or AUDIO_ONLY):
            if k is None:
                from kokoro_onnx import Kokoro
                kd = os.environ.get("KOKORO_DIR") or os.path.dirname(find_file("kokoro-v1.0.onnx") or "")
                if not kd: raise FileNotFoundError("kokoro-v1.0.onnx 없음 — 영상작업\\kokoro 확인")
                k = Kokoro(os.path.join(kd, "kokoro-v1.0.onnx"), os.path.join(kd, "voices-v1.0.bin"))
            s, sr = k.create(plain(line), voice=VOICE, speed=SPEED, lang="en-us")
            raw = os.path.join(ndir, "_raw.wav"); sf.write(raw, s, sr)
            r = 2 ** (PITCH_ST / 12)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                            f"asetrate={sr}*{r:.4f},aresample={sr},atempo={1 / r:.4f}", p], check=True)
        s, sr = sf.read(p, dtype="float32")
        idx = np.where(np.abs(s) > 0.01)[0]
        s = s[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
        out[i] = (s, sr)
    return out

# ---------------- 영상 판(plate) ----------------
def make_plate(src):
    p = os.path.join(WORK, f"plate_{src}.mp4")
    if os.path.exists(p) and (PREVIEW or AUDIO_ONLY): return p
    vf = f"fps={FPS},scale={W}:{H}:flags=lanczos,crop={W}:{AREA_H}:0:{CROP_Y}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", clip(src), "-vf", vf, "-an",
                    "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", p], check=True)
    return p

class Reader:
    """판 영상을 프레임 단위로 읽기(끝나면 마지막 프레임 유지)."""
    def __init__(self, path, w, h):
        self.w, self.h = w, h
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  stdout=subprocess.PIPE)
        self.i, self.last = -1, None
    def get(self, n):
        if n < self.i: raise RuntimeError("뒤로 읽기 불가")
        while self.i < n:
            buf = self.p.stdout.read(self.w * self.h * 3)
            if len(buf) < self.w * self.h * 3: break
            self.last = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3); self.i += 1
        return self.last

def read_all_first(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3)

def read_all_scaled(path, vf, w, h):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)

# ---------------- 바니 (크로마키 + 립싱크) — build_1019.py와 같음 ----------------
BANI_H, BANI_FEET_Y, BANI_CX = 330, 1600, 972
BCROP = (40, 0, 1040, 1860)
BANI_SS = 2

def key_rgba(a):
    a = a.astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = np.maximum(r, b)
    ratio = (g - mx) / (g + 1)
    alpha = np.clip((0.24 - ratio) / (0.24 - 0.07), 0, 1)
    g2 = np.where(g > mx, mx + (g - mx) * 0.15, g)
    am = Image.fromarray(np.clip(alpha * 255, 0, 255).astype(np.uint8), "L")
    am = am.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    out = np.dstack([r, g2, b, np.asarray(am, np.float32)])
    return np.clip(out, 0, 255).astype(np.uint8)

def load_bani():
    import lipsync
    f0 = read_all_first(clip("b1"))
    al = key_rgba(f0[BCROP[1]:BCROP[3], BCROP[0]:BCROP[2]])[..., 3] > 128
    rows = np.where(al[:, 300:700].sum(1) > 3)[0]
    top, feet = rows.min(), rows.max()
    s = BANI_H / (feet - top)
    cxs = np.where(al.sum(0) > 3)[0]; cx = (cxs.min() + cxs.max()) / 2
    s2 = s * BANI_SS
    cw, chh = BCROP[2] - BCROP[0], BCROP[3] - BCROP[1]
    bw, bh = int(round(cw * s)) * BANI_SS, int(round(chh * s)) * BANI_SS
    pos = (int(round(BANI_CX - cx * s)), int(round(BANI_FEET_Y - feet * s)))
    noses = {n: lipsync.scan(clip(n), os.path.join(WORK, f"nose_{n}.json")) for n in ("b1", "b3")}
    mouth = lipsync.Mouth(lipsync.sprites(clip, noses), s2)
    clips = {}
    for name in ("b1", "b3"):
        frames = read_all_scaled(clip(name), f"crop={cw}:{chh}:{BCROP[0]}:{BCROP[1]},scale={bw}:{bh}:flags=area", bw, bh)
        ns = noses[name]
        pts = []
        for i in range(len(frames)):
            near = [ns[j] for j in range(max(0, i - 1), min(len(ns), i + 2)) if ns[j]]
            pts.append(((np.mean([n[0] for n in near]) - BCROP[0]) * s2, (np.mean([n[1] for n in near]) - BCROP[1]) * s2)
                       if ns[i] and near else None)
        clips[name] = dict(frames=[key_rgba(f) for f in frames], nose=pts)
    return clips, pos, mouth

# ---------------- 타임라인 ----------------
def build_timeline(narr):
    tl, t = [], 0.0
    for sc in SCENES:
        d = sc["b"] - sc["a"]
        tl.append(dict(sc=sc, start=t, end=t + d, lines=[])); t += d
    lines, prev_end = [], 0.0
    for i, (sid, want, cap) in enumerate(LINES):
        s, sr = narr[i]
        st = max(want, prev_end + GAP if lines else want)
        L = dict(i=i, seg=sid, start=st, dur=len(s) / sr, cap=cap)
        lines.append(L); prev_end = st + L["dur"]
        next(g for g in tl if g["sc"]["id"] == sid)["lines"].append(L)
    total = max(tl[-1]["end"], prev_end + TAIL)
    tl[-1]["end"] = total            # 마지막 장면: 영상이 끝나도 대사가 끝날 때까지 끝 화면 유지
    return tl, lines, total

# ---------------- 그래픽 ----------------
def parse_marked(text):
    words, acc = [], False
    for part in text.split(" "):
        runs, run = [], ""
        for ch in part:
            if ch == "*":
                if run: runs.append((run, acc)); run = ""
                acc = not acc
            else: run += ch
        if run: runs.append((run, acc))
        if runs: words.append(runs)
    return words

CAP_SIZE, CAP_X, CAP_MAXW = 48, 60, 700
def caption_img(text):
    f = font(FONT_B, CAP_SIZE); sp = f.getlength(" ")
    words = parse_marked(text)
    ww = lambda w: sum(f.getlength(t) for t, _ in w)
    lines, cur, cw = [], [], 0
    for w in words:
        add = ww(w) + (sp if cur else 0)
        if cur and cw + add > CAP_MAXW: lines.append(cur); cur, cw = [w], ww(w)
        else: cur.append(w); cw += add
    if cur: lines.append(cur)
    if len(lines) > 2: print(f"⚠ 자막 3줄 이상: {text}")
    lh = int(CAP_SIZE * 1.3)
    im = Image.new("RGBA", (CAP_MAXW + 40, lh * len(lines) + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for li, l in enumerate(lines):
        x = 0
        for w in l:
            for t, acc in w:
                d.text((x, li * lh), t, font=f, fill=(TEAL if acc else (255, 255, 255)) + (255,))
                x += f.getlength(t)
            x += sp
    return im

def badge_img(n):
    f = font(FONT_XB, 45); f2 = font(FONT_B, 39)
    t, t2 = f"STEP {n}", " / 3"
    tw, tw2 = f.getlength(t), f2.getlength(t2)
    bw, bh = int(tw + tw2 + 60), 81
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=40, fill=TEAL + (255,))
    d.text((30, 14), t, font=f, fill=(12, 20, 22, 255))
    d.text((30 + tw, 20), t2, font=f2, fill=(12, 20, 22, 200))
    return im

def timer_img(prog):
    """30 SEC 원형 타이머 카드 — 1009-01과 같은 그래픽(1.5배 크기)."""
    bw, bh, SS = 264, 105, 3
    im = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw * SS - 1, bh * SS - 1), radius=21 * SS, fill=(20, 22, 24, 225),
                        outline=TEAL + (255,), width=3 * SS)
    cx, cy, r = 54 * SS, bh * SS // 2, 32 * SS
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 60), width=8 * SS)
    if prog > 0:
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * min(1, prog), fill=TEAL + (255,), width=8 * SS)
    im = im.resize((bw, bh), Image.Resampling.LANCZOS)
    ImageDraw.Draw(im).text((102, 27), "30 SEC", font=font(FONT_XB, 42), fill=(255, 255, 255, 255))
    return im

def pause_img(size):
    SS = 3; s = size * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=TEAL + (255,))
    bw, bh = s * 0.12, s * 0.42
    for x in (s * 0.36, s * 0.52):
        d.rounded_rectangle((x, (s - bh) / 2, x + bw, (s + bh) / 2), radius=int(bw * 0.3), fill=(12, 20, 22, 255))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def check_img(size=52):
    s = size * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=TEAL + (255,))
    d.line([(s * 0.27, s * 0.52), (s * 0.44, s * 0.68), (s * 0.74, s * 0.34)], fill=(12, 20, 22, 255),
           width=int(s * 0.11), joint="curve")
    return im.resize((size, size), Image.Resampling.LANCZOS)

def summary_rows():
    f = font(FONT_B, 42); fn = font(FONT_XB, 36)
    widths = [f.getlength(t) for t in SUMMARY]; w = int(max(widths) + 170)
    rows = []
    for i, txt in enumerate(SUMMARY):
        im = Image.new("RGBA", (w, 82), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 81), radius=41, fill=(10, 12, 14, 205))
        d.ellipse((13, 13, 69, 69), fill=TEAL + (255,))
        n = str(i + 1); d.text((41 - fn.getlength(n) / 2, 19), n, font=fn, fill=(12, 20, 22, 255))
        d.text((90, 16), txt, font=f, fill=(255, 255, 255, 255))
        rows.append(im)
    return rows

def make_bars():
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(fr)
    size = 72; f = font(FONT_XB, size)
    while max(f.getlength(t) for t, _ in TITLE) > W - 100: size -= 1; f = font(FONT_XB, size)
    lh = int(size * 1.25); y = (TOP - lh * len(TITLE)) / 2 + 4
    for t, acc in TITLE:
        d.text(((W - f.getlength(t)) / 2, y), t, font=f, fill=(YELLOW if acc else (255, 255, 255)) + (255,)); y += lh
    lp = find_file("LUMIVANI_background.png")
    bh = H - SUB_BOT
    if lp:
        logo = Image.open(lp).convert("RGB"); lw, lh2 = logo.size
        ch = lw * bh / W; cy = lh2 * 0.517
        fr.paste(logo.crop((0, int(cy - ch / 2), lw, int(cy + ch / 2))).resize((W, bh), Image.Resampling.LANCZOS), (0, SUB_BOT))
    else:
        print("⚠ LUMIVANI_background.png 없음 — 임시 로고")
        fl = font(FONT_XB, 60); d.text(((W - fl.getlength("LUMIVANI")) / 2, SUB_BOT + bh / 2 - 36), "LUMIVANI", font=fl, fill=TEAL + (255,))
    return fr

def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def paste_alpha(dst, src, xy, a):
    if a <= 0.003: return
    if a < 1:
        src = src.copy(); src.putalpha(src.getchannel("A").point(lambda v: int(v * a)))
    dst.alpha_composite(src, (int(round(xy[0])), int(round(xy[1]))))

def whip(arr, k, direction):
    if direction < 0: off, spd = -ease(k) ** 1.6 * W * 0.55, k
    else: off, spd = (1 - ease(k)) ** 1.6 * W * 0.55, 1 - k
    blur = int(10 + 90 * min(1, spd * 2)); n = 7
    acc = np.zeros(arr.shape, np.float32)
    for j in range(n):
        acc += np.roll(arr, int(off + (j / (n - 1) - 0.5) * blur), axis=1)
    return (acc / n).astype(np.uint8)

def narr_track(narr, lines, total, sr=24000):
    tr = np.zeros(int((total + 0.5) * sr), np.float32)
    for l in lines:
        s_, _ = narr[l["i"]]; i0 = int(l["start"] * sr); tr[i0:i0 + len(s_)] += s_
    return tr

# ---------------- 렌더 ----------------
def main():
    narr = tts_all()
    tl, lines, total = build_timeline(narr)
    print(f"total {total:.2f}s")
    for seg in tl:
        print(f"  {seg['sc']['id']}: {seg['start']:.2f}~{seg['end']:.2f}" +
              "".join(f" | {l['cap']} @{l['start']:.2f}+{l['dur']:.2f}" for l in seg["lines"]))

    if not AUDIO_ONLY or not os.path.exists(RAW):
        plates = {v: make_plate(v) for v in ("v1", "v2", "v3")}
        bars = make_bars()
        badges = {n: badge_img(n) for n in (1, 2, 3)}
        caps = {l["cap"]: caption_img(l["cap"]) for l in lines}
        srows = summary_rows(); chk = check_img()
        pimg = pause_img(84)

        bani, bpos, mouth = load_bani()
        B3_START = total - 4.2
        nf_all = int(math.ceil(total * FPS))
        import lipsync
        mouth_lv = lipsync.levels_from_audio(narr_track(narr, lines, total), 24000, FPS, nf_all + 1, lines)

        def b_idx(name, t):
            n = len(bani[name]["frames"])
            if name == "b3": return min(n - 1, int(max(0.0, t - B3_START) * 24))
            i = int(t * 24) % (2 * n - 2)
            return i if i < n else 2 * n - 2 - i

        def with_mouth(name, i, lv):
            c = bani[name]; arr = c["frames"][i]; nose = c["nose"][i]
            if nose is None: return arr
            arr = arr.copy(); mouth.paste(arr, nose, lv, 1.0); return arr

        def bani_at(t):
            lv = int(mouth_lv[min(len(mouth_lv) - 1, int(round(t * FPS)))])
            a = with_mouth("b1", b_idx("b1", t), lv)
            if t >= B3_START - 0.25:
                k = ease((t - (B3_START - 0.25)) / 0.25)
                b = with_mouth("b3", b_idx("b3", t), lv)
                a = b if k >= 0.999 else (a.astype(np.float32) * (1 - k) + b.astype(np.float32) * k).astype(np.uint8)
            im = Image.fromarray(a, "RGBA")
            return im.resize((im.width // BANI_SS, im.height // BANI_SS), Image.Resampling.LANCZOS)

        readers = {}
        def plate_frame(seg, t):
            sc = seg["sc"]; src = sc["src"]
            if src not in readers:
                for r in readers.values(): r.p.kill()
                readers.clear(); readers[src] = Reader(plates[src], W, AREA_H)
            st = sc["a"] + (t - seg["start"])
            n = min(int(round(st * FPS)), int(round(VID_LEN[src] * FPS)) - 1)
            return readers[src].get(n)

        v3_end = next(g for g in tl if g["sc"]["id"] == "end")["start"] + 3.0

        def render(t):
            si = next((i for i, s in enumerate(tl) if s["start"] <= t < s["end"]), len(tl) - 1)
            seg = tl[si]; sc = seg["sc"]
            arr = plate_frame(seg, t)
            if sc.get("hold") and t > v3_end:      # 영상이 끝난 뒤: 끝 화면에 천천히 다가가기
                z = 1 + (HOLD_ZOOM - 1) * ease((t - v3_end) / max(0.1, total - v3_end))
                cw, ch = W / z, AREA_H / z
                arr = np.asarray(Image.fromarray(arr).resize((W, AREA_H), Image.Resampling.LANCZOS,
                                 box=((W - cw) / 2, (AREA_H - ch) * 0.55, (W + cw) / 2, (AREA_H - ch) * 0.55 + ch)))
            hw = WHIP / 2
            nxt = tl[si + 1] if si + 1 < len(tl) else None
            if nxt and nxt["sc"]["trans"] == "whip" and t > seg["end"] - hw:
                arr = whip(arr, (t - (seg["end"] - hw)) / hw, -1)
            if sc["trans"] == "whip" and t < seg["start"] + hw:
                arr = whip(arr, (t - seg["start"]) / hw, +1)
            area = Image.fromarray(arr).convert("RGBA")
            # STEP 배지 (STEP 1은 첫 대사 직전에 등장)
            if sc["badge"]:
                a0 = seg["lines"][0]["start"] - 0.2 if sc["badge"] == 1 else seg["start"] + 0.15
                a = ease((t - a0) / 0.25) * (1 - ease((t - (seg["end"] - 0.3)) / 0.2))
                bi = badges[sc["badge"]]
                paste_alpha(area, bi, (W - 36 - bi.size[0], 32), a)   # 오른쪽 위(왼쪽 위 벽 선반·공유기를 가리지 않게)
            # 30 SEC 타이머
            t0, t1 = TIMER
            a = ease((t - (t0 - 0.15)) / 0.3) * (1 - ease((t - (t1 + 0.3)) / 0.3))
            if a > 0:
                ti = timer_img(max(0.0, (t - t0) / (t1 - t0)))
                paste_alpha(area, ti, (W - 36 - ti.size[0], 132), a)   # STEP 배지 아래
            # ⏸ 표시 (기기가 꺼질 때 톡 튀어나옴, 요약 목록 나올 때 사라짐)
            for ton, (px, py) in PAUSE_MARKS:
                on = ease((t - ton) / 0.3)
                if on > 0:
                    fade = 1 - ease((t - (SUM_START - 0.3)) / 0.3)
                    pop = 0.6 + 0.4 * min(1, on * 1.15) + 0.08 * math.sin(min(1, on) * math.pi)
                    sz = max(8, int(84 * pop)); im = pimg.resize((sz, sz), Image.Resampling.LANCZOS)
                    paste_alpha(area, im, (px - sz / 2, py - sz / 2), on * fade)
            # 엔딩 요약 목록 (하나씩 + 체크)
            if t >= SUM_START - 0.1:
                for i, row in enumerate(srows):
                    on = ease((t - (SUM_START + i * 0.45)) / 0.3)
                    if on <= 0: continue
                    y = 40 + i * 100
                    rx = W - 36 - 66 - row.size[0]          # 오른쪽 정렬(선반 공유기를 가리지 않게), 체크는 줄 오른쪽
                    paste_alpha(area, row, (rx + (1 - on) * 40, y), on)
                    ck = ease((t - (SUM_START + i * 0.45 + 0.3)) / 0.25)
                    if ck > 0:
                        sc_ = 0.6 + 0.4 * min(1, ck * 1.15) + 0.08 * math.sin(min(1, ck) * math.pi)
                        cs = chk.resize((max(2, int(52 * sc_)),) * 2, Image.Resampling.LANCZOS)
                        paste_alpha(area, cs, (rx + row.size[0] + 14 + 26 - cs.size[0] / 2, y + 41 - cs.size[1] / 2), ck)
            frame = bars.copy()
            frame.paste(area.convert("RGB"), (0, TOP))
            # 자막
            for j, l in enumerate(lines):
                st = l["start"] - 0.08
                en = lines[j + 1]["start"] - 0.08 if j + 1 < len(lines) else total + 1
                en = min(en, l["start"] + l["dur"] + 1.6) if j + 1 < len(lines) else en   # 긴 공백엔 자막 내림
                if st <= t < en:
                    a = ease((t - st) / 0.12) * (1 - ease((t - (en - 0.12)) / 0.12))
                    ci = caps[l["cap"]]
                    y = SUB_TOP + (SUB_BOT - SUB_TOP - ci.size[1]) / 2 + 4
                    paste_alpha(frame, ci, (CAP_X, y), a)
            frame.alpha_composite(bani_at(t), bpos)
            return frame.convert("RGB")

        if PREVIEW:
            pdir = os.path.join(HERE, "preview"); os.makedirs(pdir, exist_ok=True)
            for ts in sorted(float(x) for x in PREVIEW.split(",")):
                readers.clear()
                render(ts).save(os.path.join(pdir, f"t{ts:05.2f}.png"))
            print("preview saved"); return
        nf = int(math.ceil(total * FPS))
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-b:v", "10M", "-maxrate", "14M",
                               "-bufsize", "20M", "-pix_fmt", "yuv420p", "-profile:v", "high", RAW], stdin=subprocess.PIPE)
        import time; t0_ = time.time()
        for fi in range(nf):
            ff.stdin.write(render(fi / FPS).tobytes())
            if fi % 72 == 0 or fi == nf - 1:
                el = time.time() - t0_
                print(f"  렌더 {fi + 1}/{nf} ({(fi + 1) / nf * 100:.0f}%) — 남은 시간 약 {el / (fi + 1) * (nf - fi - 1) / 60:.1f}분", flush=True)
        ff.stdin.close(); ff.wait()

    # ---------------- 오디오 ----------------
    import soundfile as sf
    sr = 24000
    track = np.zeros(int((total + 0.5) * sr), np.float32); speech = []
    for l in lines:
        s, _ = narr[l["i"]]; i0 = int(l["start"] * sr); track[i0:i0 + len(s)] += s; speech.append(s)
    pk = np.max(np.abs(track)); track *= 0.89 / pk
    sf.write(NARR_WAV, track, sr)
    sp = np.concatenate(speech) * (0.89 / pk)
    ndb = 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    bgm = (sorted(glob.glob(os.path.join(HERE, "*bgm.mp3"))) or sorted(glob.glob(os.path.join(UP, "*bgm.mp3"))) or [None])[0]
    if bgm:
        probe = os.path.join(WORK, "bgm_probe.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bgm, "-t", str(total), "-ac", "1", "-ar", str(sr), probe], check=True)
        b, _ = sf.read(probe)
        gain = (ndb - 12.0) - 20 * math.log10(np.sqrt(np.mean(b ** 2)) + 1e-9)
        fo = total - 1.5
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", RAW, "-i", NARR_WAV, "-i", bgm, "-filter_complex",
                        f"[1:a]aresample=48000,apad[n];[2:a]aresample=48000,atrim=0:{total:.3f},volume={gain:.2f}dB,"
                        f"afade=t=in:st=0:d=0.3,afade=t=out:st={fo:.3f}:d=1.5[b];"
                        f"[n][b]amix=inputs=2:normalize=0:duration=shortest,atrim=0:{total:.3f}[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", OUT], check=True)
        print(f"BGM {os.path.basename(bgm)} gain {gain:+.1f} dB")
    else:
        print("⚠ BGM 없음 — 나레이션만")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", RAW, "-i", NARR_WAV, "-filter_complex",
                        f"[1:a]aresample=48000,apad,atrim=0:{total:.3f}[a]", "-map", "0:v", "-map", "[a]",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], check=True)
    json.dump({"total": total, "scenes": [{"id": s["sc"]["id"], "start": s["start"], "end": s["end"]} for s in tl],
               "lines": [{k: l[k] for k in ("seg", "start", "dur", "cap")} for l in lines]},
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    print("done", OUT)

if __name__ == "__main__":
    main()

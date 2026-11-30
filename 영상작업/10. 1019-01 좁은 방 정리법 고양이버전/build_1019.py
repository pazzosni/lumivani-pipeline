# -*- coding: utf-8 -*-
"""
build_1019.py — LUMIVANI 숏폼 1019-01 「좁은 옷장 정리법 3가지 — 고양이 버전」 조립 스크립트
(스토리보드 v3: 루미가 말없이 시연, 오른쪽 아래 바니가 나레이션)

화면 (새 레이아웃, 1080x1920)
  제목 바 0~280  : HOW A CAT MADE ROOM / IN A TINY CLOSET(노랑)
  영상    280~1438 : 루미 Flow 영상(9:16 원본 1080x1920에서 세로 1158만 잘라 씀)
  자막 띠 1438~1608 : 왼쪽 정렬(폭 약 720), 최대 2줄, 핵심어 청록
  로고    1608~1920 : LUMIVANI_background.png
  바니    : 초록 배경 클립을 크로마키로 지우고 오른쪽 아래(키 약 330px, 발 = 자막 띠 아래쪽)
           말하기 B1(앞뒤 왕복 반복) / 가리키기 B2(S2·S5) / 손 흔들기 B3(엔딩)

장면 (원본 클립의 쓸 구간·속도 — 찐빠 구간은 뺌, 2026-10-19 확인 결과)
  (2026-10-20 수정) 중간을 잘라 이어 붙이면 끊겨 보여서 → 클립마다 앞뒤만 다듬고 한 번에 이어 재생, 모두 1.25배
  S1 훅   : s8 첫 프레임(앉아 있는 결과 화면) 정지 + 천천히 다가감 1.35초
  S2      : s2 1.0~7.8초
  S3 STEP1: s3 0.3~7.6초
  S4 STEP1: s4 1.7~7.9초 (앞쪽 1.33→1.67 색 튐은 시작 전이라 빠짐)
  S5 STEP2: s5 1.38~7.9초 (앞쪽 1.0→1.33 방향 튐은 시작 전이라 빠짐)
  S7 STEP3: s7 0~7.9초
  S8 엔딩 : s8 0~7.95초(S1과 같은 앉은 자세에서 시작) + 요약 목록, 대사가 끝날 때까지 마지막 화면 유지
  STEP이 바뀔 때만 0.25초 휩(가로 밀기 + 모션 블러), 같은 STEP 안(S3→S4)은 컷

오디오: 바니 목소리 = Kokoro af_heart, 속도 1.05, +3반음(asetrate 1.1892 → atempo 0.8409, 길이 그대로)
        BGM Driving Ambition — 나레이션보다 12dB 낮게, 끝 1.5초 페이드아웃

사용법 (편 폴더에서, Git Bash):
  python build_1019.py                       → 1019-01_final.mp4
  PREVIEW="1.0,8.5,20.0" python build_1019.py → preview 폴더에 그 시점 PNG만
  python build_1019.py audio                 → 영상은 그대로, 소리만 다시 섞음
필요한 파일: 1019-01_s2_v3·s3_v3·s4_v3(없으면 _v3 없는 이름)·s5·s7·s8·b1·b2·b3 .mp4
            LUMIVANI_background.png, *bgm.mp3 (이 폴더 또는 바로 위 영상작업 폴더)
            Inter 폰트(영상작업\\fonts), Kokoro 모델(영상작업\\kokoro)
"""
import os, sys, glob, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(errors="replace")
    except Exception: pass
AUDIO_ONLY = len(sys.argv) > 1 and sys.argv[1].lower() == "audio"
PREVIEW = os.environ.get("PREVIEW")
EP = "1019-01"
OUT = os.path.join(HERE, f"{EP}_final.mp4")
WORK = os.path.join(HERE, "_build")
os.makedirs(WORK, exist_ok=True)
RAW = os.path.join(WORK, "video_noaudio.mp4")
NARR_WAV = os.path.join(WORK, "narration.wav")

W, H, FPS = 1080, 1920, 30
TOP, AREA_H = 280, 1158
SUB_TOP, SUB_BOT = TOP + AREA_H, 1608
TITLE = [("HOW A CAT MADE ROOM", False), ("IN A TINY CLOSET", True)]
TEAL = (64, 205, 190)
YELLOW = (255, 214, 0)

# ---------------- 파일 찾기 ----------------
def find_file(*names, dirs=None):
    dirs = dirs or [HERE, UP, os.path.join(UP, "fonts"), os.path.join(UP, "kokoro")]
    for n in names:
        for d in dirs:
            p = os.path.join(d, n)
            if os.path.exists(p): return p
    return None

def clip(name):
    p = find_file(f"{EP}_{name}_v3.mp4", f"{EP}_{name}.mp4", dirs=[HERE])
    if not p: raise FileNotFoundError(f"{EP}_{name}.mp4 없음")
    return p

def _font_path(name):
    p = find_file(name, dirs=[HERE, os.path.join(UP, "fonts"), UP, "/usr/share/fonts/opentype/inter",
                              os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"), r"C:\Windows\Fonts"])
    if not p: raise FileNotFoundError(f"{name} 폰트 없음 — 영상작업\\fonts에 넣으세요")
    return p
FONT_B, FONT_XB = _font_path("Inter-Bold.otf"), _font_path("Inter-ExtraBold.otf")
def font(p, s): return ImageFont.truetype(p, s)

# ---------------- 장면 ----------------
#  parts: 원본 클립에서 쓸 구간(초), speed: 재생 속도, y: 1920 중 잘라 쓸 윗변(원본 위·아래 약 22%는 흐린 띠)
ZOOM = 1.08
SCENES = [   # 2026-10-20: 찐빠 구간을 중간에서 잘라내지 않음(끊겨 보임) — 앞뒤만 다듬고 한 번에 이어 재생
             #             속도는 모두 1.25배 = 원본 24fps가 출력 30fps와 1:1(프레임 중복·누락 없음 → 렉 없음)
    dict(id="s1", src="s8", parts=[(0.0, 0.2)], speed=1.25, y=424, badge=None, trans=None, still=True,
         lines=["*Closet* too small?"]),                       # 앉아 있는 첫 프레임 + 천천히 다가감
    dict(id="s2", src="s2", parts=[(1.0, 7.8)], speed=1.25, y=424, badge=None, trans="cut",
         lines=["Lumi's closet is packed.", "Watch her fix it in *3 steps!*"]),
    dict(id="s3", src="s3", parts=[(0.3, 7.6)], speed=1.25, y=424, badge=1, trans="whip",
         lines=["Step one. Use *slim, matching hangers.*"]),
    dict(id="s4", src="s4", parts=[(1.7, 7.9)], speed=1.25, y=424, badge=1, trans="cut",
         lines=["They take up *way less space.*"]),
    dict(id="s5", src="s5", parts=[(1.38, 7.9)], speed=1.25, y=424, badge=2, trans="whip",
         lines=["Step two. Add a *second rail.*", "Hang *short clothes* below."]),
    dict(id="s7", src="s7", parts=[(0.0, 7.9)], speed=1.25, y=424, badge=3, trans="whip",
         lines=["Step three. Use the *top shelf.*", "Box up clothes you *wear less often.*"]),
    dict(id="s8", src="s8", parts=[(0.0, 7.95)], speed=1.25, y=424, badge=None, trans="whip",
         lines=["*Slim hangers, second rail, top-shelf boxes.*", "Try these 3 and *make room!*", "*Save this* for later."]),
]
HOOK_LEN, HOOK_ZOOM = 1.35, 1.05
LEAD = {"s1": 0.10}          # 장면 시작 → 첫 대사(기본 0.20)
GAP = 0.30                   # 대사 사이
TAIL_S8 = 1.3                # 마지막 대사 뒤 여운
XF = 0.15                    # 장면 안 구간 이음 디졸브
WHIP = 0.25                  # 휩 전환 전체 길이(나가는 쪽 절반 + 들어오는 쪽 절반)
SUMMARY = ["Slim hangers", "Second rail", "Top-shelf boxes"]

# ---------------- 나레이션 (바니 목소리) ----------------
VOICE, SPEED, PITCH_ST = "af_heart", 1.05, 3
def plain(t): return t.replace("*", "")

def tts_all():
    import soundfile as sf
    ndir = os.path.join(WORK, "narr"); os.makedirs(ndir, exist_ok=True)
    k = None
    out = {}
    for sc in SCENES:
        for i, line in enumerate(sc["lines"]):
            p = os.path.join(ndir, f"{sc['id']}_{i}.wav")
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
            out[(sc["id"], i)] = (s, sr)
    return out

# ---------------- 영상 판(plate) 준비 ----------------
def plate_len(sc):
    n = len(sc["parts"])
    return (sum(b - a for a, b in sc["parts"]) - XF * (n - 1)) / sc["speed"]

def make_plate(sc):
    """장면 클립: 구간 자르기 → 이음 디졸브 → 속도 → 30fps → 영상 영역만큼 자르기."""
    p = os.path.join(WORK, f"plate_{sc['id']}.mp4")
    if os.path.exists(p) and (PREVIEW or AUDIO_ONLY): return p
    fc, labs = [], []
    for j, (a, b) in enumerate(sc["parts"]):
        fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=24,settb=1/24[p{j}]")
        labs.append((f"p{j}", b - a))
    cur, curlen = labs[0]
    for j, (lab, ln) in enumerate(labs[1:], 1):
        fc.append(f"[{cur}][{lab}]xfade=transition=fade:duration={XF}:offset={curlen - XF:.3f}[x{j}]")
        cur, curlen = f"x{j}", curlen + ln - XF
    cw, chh = round(W / ZOOM), round(AREA_H / ZOOM)          # 위·아래 흐린 띠를 피해 1.08배 확대
    fc.append(f"[{cur}]setpts=PTS/{sc['speed']},fps={FPS},crop={cw}:{chh}:{(W - cw) // 2}:{sc['y']},"
              f"scale={W}:{AREA_H}:flags=lanczos[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", clip(sc["src"]), "-filter_complex", ";".join(fc),
                    "-map", "[v]", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", p], check=True)
    return p

class Reader:
    """판 영상을 프레임 단위로 읽기(끝나면 마지막 프레임 유지)."""
    def __init__(self, path, w, h, fmt="rgb24", ch=3):
        self.w, self.h, self.ch = w, h, ch
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", fmt, "-"],
                                  stdout=subprocess.PIPE)
        self.i, self.last = -1, None
    def get(self, n):
        while self.i < n:
            buf = self.p.stdout.read(self.w * self.h * self.ch)
            if len(buf) < self.w * self.h * self.ch: break
            self.last = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, self.ch); self.i += 1
        return self.last

def read_all(path, w, h):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)

# ---------------- 바니 (크로마키) ----------------
BANI_H, BANI_FEET_Y, BANI_CX = 330, 1600, 972
BCROP = (40, 0, 1040, 1860)       # 원본에서 오른쪽 아래 ✦ 표시·가장자리 제외

def key_rgba(a):
    """초록 배경 제거: (g - max(r,b)) / g 비율로 투명도, 초록 번짐 제거."""
    a = a.astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = np.maximum(r, b)
    ratio = (g - mx) / (g + 1)
    alpha = np.clip((0.24 - ratio) / (0.24 - 0.07), 0, 1)
    g2 = np.where(g > mx, mx + (g - mx) * 0.15, g)          # despill
    am = Image.fromarray(np.clip(alpha * 255, 0, 255).astype(np.uint8), "L")
    am = am.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))   # 가장자리 1px 안쪽 + 부드럽게
    out = np.dstack([r, g2, b, np.asarray(am, np.float32)])
    return np.clip(out, 0, 255).astype(np.uint8)

BANI_SS = 2          # 바니는 2배 크기로 준비 → 입 붙인 뒤 줄임(가장자리 부드럽게)

def load_bani():
    """바니 클립: 초록 지운 2배 크기 프레임 + 프레임마다 코 위치(입 붙일 기준)."""
    import lipsync
    src0 = clip("b1")
    f0 = read_all_first(src0)
    al = key_rgba(f0[BCROP[1]:BCROP[3], BCROP[0]:BCROP[2]])[..., 3] > 128
    rows = np.where(al[:, 300:700].sum(1) > 3)[0]
    top, feet = rows.min(), rows.max()
    s = BANI_H / (feet - top)                      # 크기 기준: B1 첫 프레임의 귀 끝~발끝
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
        area = float(np.median([n[2] for n in ns if n]))
        pts = []
        for i in range(len(frames)):            # 코 위치 3프레임 평균(떨림 줄임), 못 찾은 프레임은 None
            near = [ns[j] for j in range(max(0, i - 1), min(len(ns), i + 2)) if ns[j]]
            pts.append(((np.mean([n[0] for n in near]) - BCROP[0]) * s2, (np.mean([n[1] for n in near]) - BCROP[1]) * s2)
                       if ns[i] and near else None)
        clips[name] = dict(frames=[key_rgba(f) for f in frames], nose=pts, area=area)
    return clips, pos, mouth

def read_all_first(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3)

def read_all_scaled(path, vf, w, h):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)

# ---------------- 타임라인 ----------------
def build_timeline(narr):
    t = 0.0
    tl = []
    for k, sc in enumerate(SCENES):
        st = t
        lt = st + LEAD.get(sc["id"], 0.20)
        L = []
        for i, line in enumerate(sc["lines"]):
            s, sr = narr[(sc["id"], i)]
            d = len(s) / sr
            L.append(dict(seg=sc["id"], i=i, start=lt, dur=d, cap=line))
            lt += d + GAP
        need = (L[-1]["start"] + L[-1]["dur"] - st) + (TAIL_S8 if sc["id"] == "s8" else 0.25)
        dur = max(HOOK_LEN if sc.get("still") else plate_len(sc), need)
        tl.append(dict(sc=sc, start=st, end=st + dur, plate=plate_len(sc), lines=L))
        t = st + dur
    return tl, t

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

CAP_SIZE, CAP_X, CAP_MAXW = 48, 60, 720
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

def summary_rows():
    f = font(FONT_B, 44); fn = font(FONT_XB, 38)
    rows = []
    for i, txt in enumerate(SUMMARY):
        w = int(f.getlength(txt) + 150)
        im = Image.new("RGBA", (w, 84), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 83), radius=42, fill=(10, 12, 14, 200))
        d.ellipse((14, 14, 70, 70), fill=TEAL + (255,))
        n = str(i + 1); d.text((42 - fn.getlength(n) / 2, 19), n, font=fn, fill=(12, 20, 22, 255))
        d.text((92, 16), txt, font=f, fill=(255, 255, 255, 255))
        rows.append(im)
    return rows

def make_bars():
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(fr)
    size = 72
    f = font(FONT_XB, size)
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
    """k 0→1: 가로로 밀려남(+모션 블러). direction -1 = 왼쪽으로 나감, +1 = 오른쪽에서 들어옴."""
    if direction < 0: off, spd = -ease(k) ** 1.6 * W * 0.55, k
    else: off, spd = (1 - ease(k)) ** 1.6 * W * 0.55, 1 - k
    blur = int(10 + 90 * min(1, spd * 2))
    n = 7
    acc = np.zeros(arr.shape, np.float32)
    for j in range(n):
        o = int(off + (j / (n - 1) - 0.5) * blur)
        acc += np.roll(arr, o, axis=1)
    return (acc / n).astype(np.uint8)

def narr_track(narr, lines, total, sr=24000):
    """대사를 제자리에 놓은 나레이션 트랙(정규화 전)."""
    tr = np.zeros(int((total + 0.5) * sr), np.float32)
    for l in lines:
        s_, _ = narr[(l["seg"], l["i"])]
        i0 = int(l["start"] * sr); tr[i0:i0 + len(s_)] += s_
    return tr

# ---------------- 렌더 ----------------
def main():
    narr = tts_all()
    tl, total = build_timeline(narr)
    print(f"total {total:.2f}s")
    for seg in tl:
        print(f"  {seg['sc']['id']}: {seg['start']:.2f}~{seg['end']:.2f} (영상 {seg['plate']:.2f}s)" +
              "".join(f" | {l['cap']} @{l['start']:.2f}+{l['dur']:.2f}" for l in seg["lines"]))
    lines = [l for seg in tl for l in seg["lines"]]

    if not AUDIO_ONLY or not os.path.exists(RAW):
        plates = {seg["sc"]["id"]: make_plate(seg["sc"]) for seg in tl}
        bars = make_bars()
        badges = {n: badge_img(n) for n in (1, 2, 3)}
        caps = {l["cap"]: caption_img(l["cap"]) for l in lines}
        srows = summary_rows()

        # 바니 일정: 기본은 B1(말하기, 앞뒤 왕복 반복), 엔딩 4.2초는 B3(손 흔들기, 원본 0~4.3초 — 4.5초 깡충 전 구간)
        # (B2 가리키기는 옆으로 돌아 입이 안 보여 립싱크가 안 되므로 쓰지 않음 — 2026-10-20)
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
            arr = arr.copy()
            mouth.paste(arr, nose, lv, 1.0)
            return arr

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
            sid = seg["sc"]["id"]
            if sid not in readers:
                for r in readers.values(): r.p.kill()
                readers.clear()
                readers[sid] = Reader(plates[sid], W, AREA_H)
            n = 0 if seg["sc"].get("still") else int(round((t - seg["start"]) * FPS))
            return readers[sid].get(n)

        def render(t):
            si = next((i for i, s in enumerate(tl) if s["start"] <= t < s["end"]), len(tl) - 1)
            seg = tl[si]; sc = seg["sc"]
            arr = plate_frame(seg, t)
            if sc.get("still"):        # 정지 화면에 천천히 다가가기(움직임은 카메라만)
                z = 1 + (HOOK_ZOOM - 1) * ease((t - seg["start"]) / (seg["end"] - seg["start"]))
                im0 = Image.fromarray(arr); cw, ch = W / z, AREA_H / z
                arr = np.asarray(im0.resize((W, AREA_H), Image.Resampling.LANCZOS,
                                            box=((W - cw) / 2, (AREA_H - ch) * 0.6, (W + cw) / 2, (AREA_H - ch) * 0.6 + ch)))
            hw = WHIP / 2
            nxt = tl[si + 1] if si + 1 < len(tl) else None
            if nxt and nxt["sc"]["trans"] == "whip" and t > seg["end"] - hw:
                arr = whip(arr, (t - (seg["end"] - hw)) / hw, -1)
            if sc["trans"] == "whip" and t < seg["start"] + hw:
                arr = whip(arr, (t - seg["start"]) / hw, +1)
            area = Image.fromarray(arr).convert("RGBA")
            # STEP 배지
            if sc["badge"]:
                first = si == 0 or tl[si - 1]["sc"]["badge"] != sc["badge"]
                a = ease((t - seg["start"] - 0.15) / 0.25) if first else 1.0
                last = si + 1 >= len(tl) or tl[si + 1]["sc"]["badge"] != sc["badge"]
                if last: a *= 1 - ease((t - (seg["end"] - 0.3)) / 0.2)
                paste_alpha(area, badges[sc["badge"]], (36, 32), a)
            # 엔딩 요약 목록 (첫 대사에 맞춰 하나씩)
            if sc["id"] == "s8":
                l0 = seg["lines"][0]
                for i, row in enumerate(srows):
                    on = ease((t - (l0["start"] + l0["dur"] * i / 3 - 0.05)) / 0.25)
                    paste_alpha(area, row, (36 + (1 - on) * -40, 40 + i * 100), on)
            frame = bars.copy()
            frame.paste(area.convert("RGB"), (0, TOP))
            # 자막
            for seg2 in tl:
                LL = seg2["lines"]
                for j, l in enumerate(LL):
                    st = max(l["start"] - 0.08, seg2["start"])
                    en = LL[j + 1]["start"] - 0.08 if j + 1 < len(LL) else seg2["end"] - 0.05
                    if seg2["sc"]["id"] == "s8" and j + 1 == len(LL): en = total + 1
                    if st <= t < en:
                        a = ease((t - st) / 0.12) * (1 - ease((t - (en - 0.12)) / 0.12))
                        ci = caps[l["cap"]]
                        y = SUB_TOP + (SUB_BOT - SUB_TOP - ci.size[1]) / 2 + 4
                        paste_alpha(frame, ci, (CAP_X, y), a)
            # 바니
            frame.alpha_composite(bani_at(t), bpos)
            return frame.convert("RGB")

        if PREVIEW:
            pdir = os.path.join(HERE, "preview"); os.makedirs(pdir, exist_ok=True)
            for ts in sorted(float(x) for x in PREVIEW.split(",")):
                render(ts).save(os.path.join(pdir, f"t{ts:05.2f}.png"))
            print("preview saved"); return
        nf = int(math.ceil(total * FPS))
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-b:v", "10M", "-maxrate", "14M",
                               "-bufsize", "20M", "-pix_fmt", "yuv420p", "-profile:v", "high", RAW], stdin=subprocess.PIPE)
        import time; t0 = time.time()
        for fi in range(nf):
            ff.stdin.write(render(fi / FPS).tobytes())
            if fi % 90 == 0 or fi == nf - 1:
                el = time.time() - t0
                print(f"  렌더 {fi + 1}/{nf} ({(fi + 1) / nf * 100:.0f}%) — 남은 시간 약 {el / (fi + 1) * (nf - fi - 1) / 60:.1f}분", flush=True)
        ff.stdin.close(); ff.wait()

    # ---------------- 오디오 ----------------
    import soundfile as sf
    sr = 24000
    track = np.zeros(int((total + 0.5) * sr), np.float32); speech = []
    for l in lines:
        s, _ = narr[(l["seg"], l["i"])]
        i0 = int(l["start"] * sr); track[i0:i0 + len(s)] += s; speech.append(s)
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

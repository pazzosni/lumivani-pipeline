# -*- coding: utf-8 -*-
"""
build_1124.py — LUMIVANI 숏폼 1124-01 「바니 잔소리: 쇼핑 계정 3가지」 조립 스크립트
(build_1120.py 기반 — 화면 배치(11/15)·바니 립싱크(왼쪽 아래)·STEP 배지·요약·오디오 규칙 동일)

새 컨셉(11/22 오너 회의 ①, 1112-01과 같은 주제·다른 컨셉): 잔소리 꽁트 — 루미가 잘못하려는 순간 바니가 막음. STEP마다 막는 방식이 다름
  훅   : Seedance 2.5 Flash 클립(d4_꽁트훅_seedance_clean.mp4) — 바니가 들어와 종이로 '퉁'(BONK!)
  STEP1: 비밀번호 하나로 모든 문 → 가게마다 다른 열쇠(비밀번호 관리자)
  STEP2: 루미 "Password only. Done!" → 레코드 긁는 소리와 함께 화면 정지·흑백 + WAIT! 도장 → 2단계 로그인
  STEP3: 루미 "90% off? Tap it!" → 되감기(◀◀ REWIND) → 링크 안 누르고 주소 직접 입력
  마무리: 요약 3줄 + 공유 유도 한 줄
그림: 22번 편(1112-01) 그림 재사용, 오른쪽 아래 반짝이 표시는 wm_clean.py로 지움
사용법 (편 폴더): python3 build_1124.py / PREVIEW="2.9,8,15" python3 build_1124.py / python3 build_1124.py audio
"""
import os, sys, glob, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
# lipsync.py: 편 폴더 → 영상작업 → 영상작업\\scripts → 영상작업 아래 다른 편 폴더 순서로 찾음
LIPSYNC_DIR = None
for _d in [HERE, UP, os.path.join(UP, "scripts")] + sorted(glob.glob(os.path.join(UP, "*")), reverse=True):
    if os.path.isfile(os.path.join(_d, "lipsync.py")):
        if _d not in sys.path: sys.path.insert(1, _d)
        LIPSYNC_DIR = _d; break
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(errors="replace")
    except Exception: pass
AUDIO_ONLY = len(sys.argv) > 1 and sys.argv[1].lower() == "audio"
PREVIEW = os.environ.get("PREVIEW")
EP = "1124-01"
FINAL_DIR = os.path.join(HERE, "final"); os.makedirs(FINAL_DIR, exist_ok=True)      # 2026-11-16 사용자 지시: 파이널 영상은 편 폴더 안 final 폴더에 저장
OUT = os.path.join(FINAL_DIR, f"{EP}_final.mp4")
WORK = os.path.join(HERE, "_build")
os.makedirs(WORK, exist_ok=True)
RAW = os.path.join(WORK, "video_noaudio.mp4")
NARR_WAV = os.path.join(WORK, "narration.wav")

sys.path.insert(0, HERE); import icon_fx
W, H, FPS = 1080, 1920, 24          # Flow 영상이 24fps → 출력도 24fps(프레임 중복·누락 없음)
TOP, AREA_H = 410, 1090          # 2026-11-15 새 배치: 폰에서 위아래가 잘려도 제목이 보이게(유튜브 검색 150, 인스타 100+계정 이름 130)
SUB_TOP, SUB_BOT = TOP + AREA_H, 1670
TITLE_Y = 234                       # 제목 첫 줄 시작(글자 윗변 약 245)
CROP_Y = {"vh": 415, "v1": 415, "v2": 415, "v3": 415}   # make_motion_1113.py가 가운데 띠 기준으로 만듦
TITLE = [("SAME PASSWORD", False), ("EVERYWHERE?", True)]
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
    p = find_file(f"{EP}_{name}.mp4", dirs=[HERE, UP] + sorted(glob.glob(os.path.join(UP, "*"))))
    if not p and name in ("b1", "b3"):     # 바니 클립은 예전 편 것을 그대로 씀(1019-01·1023-01 등)
        for d in (HERE, UP):
            g = sorted(glob.glob(os.path.join(d, f"*_{name}.mp4"))) + sorted(glob.glob(os.path.join(d, "*", f"*_{name}.mp4")))
            if g: p = g[-1]; break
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
import make_demos as MD                       # 같은 폴더: 말풍선·태그·효과음·단어 팝 도구
from wm_clean import clean as wm_clean
P22 = os.path.join(UP, "22. 1112-01 온라인 쇼핑 계정 지키는 3가지")
HOOK_CLIP = os.path.join(HERE, "Seedance_클립", "d4_꽁트훅_seedance_clean.mp4")
HOOK_CY = 330                                 # 클립(1080x1920로 키운 것)에서 그림 칸으로 잘라 올 윗변
HOOK_LEN = 5.0
LINES = [
    ("hook", 3.05, "Same password? *Seriously?!*"),
    ("s1",   0,    "One leak opens *every store.*"),
    ("s1",   0,    "Use a *different password* for each one."),
    ("s1",   0,    "A *password manager* remembers them."),
    ("s2",   0,    "No *two-step login?*"),
    ("s2",   0,    "Turn it on. It sends a *code* to you."),
    ("s2",   0,    "Now a password alone is *not enough.*"),
    ("s3",   0,    "A deal link in a text? *Don't tap.*"),
    ("s3",   0,    "*Type* the store's address yourself."),
    ("end",  0,    "*Send this* to someone who shops online."),
]
SAY = {}
ICONS = {}
ICON_LEAD, ICON_SFX_GAIN = 0.30, 0.55
KNOCKS = []
GLITCH = []
GAP = 0.30
BGM_BELOW_DB = 12.0       # 1번 bridge-n (기본 12)
TAIL = 0.8
WHIP = 0.25
HOLD_ZOOM = 1.04
SUMMARY = ["A password per store", "Turn on two-step login", "Type the address yourself"]
SUM_START = None          # None이면 end 장면 시작 + 0.3초

# ---------------- 나레이션 (바니 목소리) ----------------
# 2026-11-11부터: af_heart + af_bella 반반 섞음, 속도 1.0, 음 높이 그대로(올리지 않음) — 사용자 선택(샘플 5번)
VOICE_MIX, SPEED, PITCH_ST = {"af_heart": 0.5, "af_bella": 0.5}, 1.0, 0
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
                mp = find_file("kokoro-v1.0.onnx", "kokoro-v1_0.onnx")
                if os.environ.get("KOKORO_DIR"): mp = find_file("kokoro-v1.0.onnx", "kokoro-v1_0.onnx", dirs=[os.environ["KOKORO_DIR"]])
                if not mp: raise FileNotFoundError("kokoro-v1.0.onnx 없음 — 영상작업\\kokoro 확인")
                vp = find_file("voices-v1.0.bin", "voices-v1_0.bin", dirs=[os.path.dirname(mp)]) or find_file("voices-v1.0.bin")
                k = Kokoro(mp, vp)
            style = sum(k.get_voice_style(v) * w for v, w in VOICE_MIX.items())
            s, sr = k.create(SAY.get(i, plain(line)), voice=style, speed=SPEED, lang="en-us")
            raw = os.path.join(ndir, "_raw.wav"); sf.write(raw, s, sr)
            r = 2 ** (PITCH_ST / 12)
            if PITCH_ST:
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                                f"asetrate={sr}*{r:.4f},aresample={sr},atempo={1 / r:.4f}", p], check=True)
            else:
                sf.write(p, s, sr)
        s, sr = sf.read(p, dtype="float32")
        idx = np.where(np.abs(s) > 0.01)[0]
        s = s[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
        out[i] = (s, sr)
    return out

# ---------------- 영상 판(plate) ----------------
def make_plate(src):
    p = os.path.join(WORK, f"plate_{src}.mp4")
    if os.path.exists(p) and (PREVIEW or AUDIO_ONLY): return p
    vf = f"fps={FPS},scale={W}:{H}:flags=lanczos,crop={W}:{AREA_H}:0:{CROP_Y[src]}"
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
BANI_H, BANI_FEET_Y, BANI_CX = 330, 1662, 108      # 1023-01부터 왼쪽 아래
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
EV = {}
def build_timeline(narr):
    d = lambda i: len(narr[i][0]) / narr[i][1]
    st = {}
    st[0] = LINES[0][1]
    S1 = HOOK_LEN
    st[1] = max(S1 + 0.15, st[0] + d(0) + GAP); st[2] = st[1] + d(1) + GAP; st[3] = st[2] + d(2) + GAP
    S2 = st[3] + d(3) + 0.45; FRZ = S2 + 1.35
    st[4] = FRZ + 0.30; st[5] = st[4] + d(4) + GAP; st[6] = st[5] + d(5) + GAP
    S3 = st[6] + d(6) + 0.45; RW0 = S3 + 1.35; RW1 = RW0 + 0.75
    st[7] = RW1 + 0.10; st[8] = st[7] + d(7) + GAP
    E = st[8] + d(8) + 0.45
    st[9] = E + 0.35
    total = st[9] + d(9) + TAIL
    EV.update(S1=S1, S2=S2, FRZ=FRZ, S3=S3, RW0=RW0, RW1=RW1, E=E, total=total)
    bounds = [("hook", 0, S1, None), ("s1", S1, S2, 1), ("s2", S2, S3, 2), ("s3", S3, E, 3), ("end", E, total, None)]
    tl = [dict(sc=dict(id=k, badge=bd, trans=("whip" if k in ("s2", "s3") else "cut")), start=a_, end=b_, lines=[]) for k, a_, b_, bd in bounds]
    lines = []
    for i, (sid, _, cap) in enumerate(LINES):
        L = dict(i=i, seg=sid, start=st[i], dur=d(i), cap=cap); lines.append(L)
        next(g for g in tl if g["sc"]["id"] == sid)["lines"].append(L)
    return tl, lines, total

# ---------------- 그림 칸(1080x1090) 연출 ----------------
AW = 1080
_IM = {}
def aflash(im, a):
    if a <= 0: return im
    return Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (255, 255, 255)), min(1, a)).convert("RGBA")
def pic(n):
    if n not in _IM:
        im = wm_clean(Image.open(os.path.join(P22, f"1112-01_{n}.jpg")).convert("RGB"))
        _IM[n] = im.resize((AW, round(im.height * AW / im.width)), Image.Resampling.LANCZOS)
    return _IM[n]
def view(n, z=1.0, cx=0.5, cy=0.52):
    im = pic(n) if isinstance(n, str) else n; ih = im.height
    cw, ch = AW / z, AREA_H / z
    x0 = min(max(cx * AW - cw / 2, 0), AW - cw); y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
    return im.resize((AW, AREA_H), Image.Resampling.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")
class HookReader:
    def __init__(self): self.r = None
    def get(self, n):
        if self.r is None or n < self.r.i:
            if self.r: self.r.p.kill()
            path = os.path.join(WORK, "plate_hook.mp4")
            if not os.path.exists(path):
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", HOOK_CLIP, "-vf",
                                f"fps={FPS},scale={W}:{H}:flags=lanczos,crop={W}:{AREA_H}:0:{HOOK_CY}", "-an",
                                "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", path], check=True)
            self.r = Reader(path, W, AREA_H)
        return self.r.get(n)
HOOK = HookReader()
SHOTS = None
def shots():
    e = EV; L = lambda i: LST[i]["start"]
    return [  # (시작, 끝, 그림, z0, z1, cx, cy)
        (e["S1"], L(2) - 0.1, "s2a", 1.00, 1.07, 0.5, 0.52),
        (L(2) - 0.1, L(3) - 0.1, "s2b", 1.00, 1.06, 0.6, 0.55),
        (L(3) - 0.1, e["S2"], "s2b", 1.75, 1.85, 0.74, 0.64),
        (e["S2"], e["FRZ"], "s1a", 1.00, 1.08, 0.55, 0.50),
        (L(5) - 0.1, L(6) - 0.1, "s1b", 1.00, 1.06, 0.55, 0.50),
        (L(6) - 0.1, e["S3"], "s1c", 1.05, 1.12, 0.52, 0.50),
        (e["S3"], e["RW0"], "s3a", 1.00, 1.16, 0.45, 0.50),
        (e["RW1"], L(8) - 0.1, "s3b", 1.05, 1.10, 0.55, 0.52),
        (L(8) - 0.1, e["E"], "s3c", 1.00, 1.07, 0.6, 0.50),
        (e["E"], 999, "e1", 1.00, 1.08, 0.6, 0.50),
    ]
LST = []
_frz = {}
def sh_frame(t, sh):
    a_, b_, n, z0, z1, cx, cy = sh; u = (t - a_) / max(0.1, b_ - a_)
    return view(n, (z0 + (z1 - z0) * ease(u)) * (1 + 0.05 * max(0, 1 - (t - a_) / 0.1)), cx, cy)
def rewind_marks(area, k):
    d = ImageDraw.Draw(area); rng = np.random.default_rng(int(k * 1000))
    for _ in range(5):                                # 테이프 되감기 줄(가로 흰 줄, 화면 휨 없음)
        y = rng.integers(0, AREA_H); d.rectangle((0, y, AW, y + rng.integers(3, 9)), fill=(255, 255, 255, 120))
    cx, cy = 540, 300; s = 58
    for dx in (-s, 0):                                # ◀◀ 표시
        d.polygon([(cx + dx + s * 0.9, cy - s * 0.7), (cx + dx + s * 0.9, cy + s * 0.7), (cx + dx - s * 0.1, cy)], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
    MD.tag(area, "REWIND", 540, 410, (20, 20, 20), size=60)
def area_at(t):
    e = EV
    if t < e["S1"]:                                   # 훅: Seedance 꽁트 클립
        area = Image.fromarray(HOOK.get(min(int(t * FPS), int(HOOK_LEN * FPS) - 1))).convert("RGBA")
        if 0.15 <= t < 2.2: MD.bubble(area, "Same password for every store. Easy!", t - 0.15, x=60, y=40)
        if t >= 2.85:
            MD.burst(area, 560, 430, (t - 2.85) / 0.25)
            MD.tag(area, "BONK!", 780, 200, MD.RED, size=96, rot=12, sc=0.5 + 0.5 * pop((t - 2.85) / 0.3), alpha=1 - ease((t - 4.1) / 0.25))
            area = aflash(area, max(0, 0.7 - (t - 2.85) / 0.08))
        return area
    if e["FRZ"] <= t < LST[5]["start"] - 0.1:         # STEP2: 화면 정지 + 흑백 + WAIT!
        if "f" not in _frz:
            f = sh_frame(e["FRZ"] - 0.001, SHOTS[3]); g = f.convert("L").convert("RGB")
            _frz["f"] = Image.blend(f.convert("RGB"), g, 0.75).convert("RGBA")
        k = t - e["FRZ"]; area = _frz["f"].copy()
        dx = 14 * math.sin(k * 90) * max(0, 1 - k / 0.25)
        if dx: area = area.transform(area.size, Image.AFFINE, (1, 0, dx, 0, 1, 0))
        MD.tag(area, "WAIT!", 540, 330, MD.RED, size=130, rot=-10, sc=0.5 + 0.5 * pop(k / 0.3))
        return aflash(area, max(0, 0.6 - k / 0.08))
    if e["RW0"] <= t < e["RW1"]:                      # STEP3: 되감기
        k = (t - e["RW0"]) / (e["RW1"] - e["RW0"])
        back = e["RW0"] - (e["RW0"] - e["S3"]) * ease(k)          # 방금 장면을 거꾸로 빠르게
        area = sh_frame(back, SHOTS[6])
        area = Image.blend(area.convert("RGB"), Image.new("RGB", area.size, (40, 60, 120)), 0.25).convert("RGBA")
        rewind_marks(area, k); return area
    sh = next((x for x in SHOTS if x[0] <= t < x[1]), SHOTS[-1])
    area = sh_frame(t, sh)
    if sh[2] == "s1a" and t >= e["S2"] + 0.2: MD.bubble(area, "Password only. Done!", t - (e["S2"] + 0.2), x=60, y=150)
    if sh[2] == "s3a" and t >= e["S3"] + 0.2: MD.bubble(area, "90% off? Tap it!", t - (e["S3"] + 0.2), x=60, y=150)
    if sh[2] == "s2a" and t >= e["S1"] + 0.6:
        for j, x in enumerate((200, 540, 880)):
            u = t - (e["S1"] + 0.6 + j * 0.25)
            if u >= 0: MD.tag(area, "OPEN", x, 260, MD.RED, size=58, sc=0.5 + 0.5 * pop(u / 0.3))
    return area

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

CAP_SIZE, CAP_X, CAP_MAXW = 48, 320, 700         # 1023-01부터 바니 오른쪽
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

def cap_pop(text, tt, dur):
    """caption_img와 같은 자리·줄바꿈, 단어가 대사 속도에 맞춰 차례로 튀어나옴"""
    f = font(FONT_B, CAP_SIZE); sp = f.getlength(" ")
    words = parse_marked(text); ww = lambda w: sum(f.getlength(t_) for t_, _ in w)
    lines_, cur, cw = [], [], 0
    for w in words:
        add = ww(w) + (sp if cur else 0)
        if cur and cw + add > CAP_MAXW: lines_.append(cur); cur, cw = [w], ww(w)
        else: cur.append(w); cw += add
    if cur: lines_.append(cur)
    lh = int(CAP_SIZE * 1.3); im = Image.new("RGBA", (CAP_MAXW + 60, lh * len(lines_) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    step = max(0.06, min(0.3, dur * 0.8 / max(1, len(words)))); idx = 0
    for li, l in enumerate(lines_):
        x = 0
        for w in l:
            u = (tt - idx * step) / 0.14; idx += 1; wwid = ww(w)
            if u >= 0:
                k = 0.6 + 0.4 * pop(u); fs = font(FONT_B, max(8, int(CAP_SIZE * k)))
                xx = x + wwid * (1 - k) / 2; yy = li * lh + CAP_SIZE * (1 - k) / 2
                for t_, acc in w:
                    d.text((xx, yy), t_, font=fs, fill=(TEAL if acc else (255, 255, 255)) + (255,)); xx += fs.getlength(t_)
            x += wwid + sp
    return im

def badge_img(n):
    # 2026-11-13: 단계 표시를 노란 알약 "STEP n"으로 바꿈(그림 맨 위 가운데) — 사용자 확정 예시 B
    f = font(FONT_XB, 56)
    t = f"STEP {n}"
    tw = f.getlength(t)
    bw, bh, SS = int(tw + 84), 100, 3
    im = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw * SS - 1, bh * SS - 1), radius=bh * SS // 2, fill=YELLOW + (255,), outline=(0, 0, 0, 255), width=3 * SS)
    im = im.resize((bw, bh), Image.Resampling.LANCZOS)
    ImageDraw.Draw(im).text((42, 15), t, font=f, fill=(0, 0, 0, 255))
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
    lh = int(size * 1.25); y = TITLE_Y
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
def pop(u): u = max(0.0, min(1.0, u)); return 1 - math.exp(-7 * u) * math.cos(10 * u)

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
def preflight():
    """렌더 전에 모든 파일 위치를 찾아 보여주고, 없으면 무엇이 어디 있어야 하는지 알려 주고 멈춤."""
    items = []
    items.append(("훅 클립", HOOK_CLIP if os.path.exists(HOOK_CLIP) else None))
    for n in ("b1", "b3"):
        try: items.append((f"영상 {n}", clip(n)))
        except FileNotFoundError: items.append((f"영상 {n}", None))
    items.append(("lipsync.py", os.path.join(LIPSYNC_DIR, "lipsync.py") if LIPSYNC_DIR else None))
    items.append(("로고 LUMIVANI_background.png", find_file("LUMIVANI_background.png")))
    bgm = (sorted(glob.glob(os.path.join(HERE, "*bgm.mp3"))) or sorted(glob.glob(os.path.join(UP, "*bgm.mp3"))) or [None])[0]
    items.append(("BGM *bgm.mp3", bgm))
    items.append(("Kokoro 모델", find_file("kokoro-v1.0.onnx", "kokoro-v1_0.onnx")))
    items.append(("Kokoro 목소리", find_file("voices-v1.0.bin", "voices-v1_0.bin")))
    items.append(("폰트 Inter-Bold", FONT_B)); items.append(("폰트 Inter-ExtraBold", FONT_XB))
    print("=== 파일 위치 점검 ===")
    print(f"편 폴더  : {HERE}\n영상작업 : {UP}")
    miss = [k for k, v in items if not v]
    for k, v in items:
        print(f"  {'OK ' if v else '없음'} {k:<26} {v or ''}")
    if miss:
        print("\n[중단] 찾지 못한 파일: " + ", ".join(miss))
        print("편 영상·바니 클립·lipsync.py는 편 폴더에, 로고·BGM은 편 폴더 또는 영상작업 폴더에,")
        print("Kokoro는 영상작업\\kokoro, 폰트는 영상작업\\fonts에 두세요.")
        sys.exit(1)
    print("=== 모두 찾음 — 시작합니다 ===\n")

def main():
    global SUM_START
    preflight()
    narr = tts_all()
    tl, lines, total = build_timeline(narr)
    if SUM_START is None:
        SUM_START = next(g for g in tl if g["sc"]["id"] == "end")["start"] + 0.3
    print(f"total {total:.2f}s")
    for seg in tl:
        print(f"  {seg['sc']['id']}: {seg['start']:.2f}~{seg['end']:.2f}" +
              "".join(f" | {l['cap']} @{l['start']:.2f}+{l['dur']:.2f}" for l in seg["lines"]))

    if not AUDIO_ONLY or not os.path.exists(RAW):
        global SHOTS
        LST[:] = lines; SHOTS = shots()
        bars = make_bars()
        badges = {n: badge_img(n) for n in (1, 2, 3)}
        caps = {l["cap"]: caption_img(l["cap"]) for l in lines}
        srows = summary_rows(); chk = check_img()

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

        def render(t):
            si = next((i for i, s_ in enumerate(tl) if s_["start"] <= t < s_["end"]), len(tl) - 1)
            seg = tl[si]; sc = seg["sc"]
            arr = np.asarray(area_at(t).convert("RGB"))
            hw = WHIP / 2
            nxt = tl[si + 1] if si + 1 < len(tl) else None
            if nxt and nxt["sc"]["trans"] == "whip" and t > seg["end"] - hw:
                arr = whip(arr, (t - (seg["end"] - hw)) / hw, -1)
            if sc["trans"] == "whip" and t < seg["start"] + hw:
                arr = whip(arr, (t - seg["start"]) / hw, +1)
            area = Image.fromarray(arr).convert("RGBA")
            for l in lines:                              # 아이콘 팝업: 배경 흐림 + 가운데 아이콘(바뀌는 모습)
                if l["i"] in ICONS:
                    area = icon_fx.popup(area, ICONS[l["i"]], t - (l["start"] + ICON_LEAD))
            # STEP 배지 (STEP 1은 첫 대사 직전에 등장)
            if sc["badge"]:
                a0 = seg["start"] + 0.15
                a = ease((t - a0) / 0.25) * (1 - ease((t - (seg["end"] - 0.3)) / 0.2))
                bi = badges[sc["badge"]]
                paste_alpha(area, bi, ((W - bi.size[0]) // 2, 30), a)   # 맨 위 가운데(2026-11-13)
            # 엔딩 요약 목록 (하나씩 + 체크)
            if t >= SUM_START - 0.1:
                for i, row in enumerate(srows):
                    on = ease((t - (SUM_START + i * 0.45)) / 0.3)
                    if on <= 0: continue
                    y = 40 + i * 100
                    rx = 36                                  # 1023-01: 왼쪽 정렬(오른쪽은 루미 얼굴과 겹침), 체크는 줄 오른쪽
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
                en = min(en, next(g["end"] for g in tl if g["sc"]["id"] == l["seg"]))           # 장면이 바뀌면 자막도 내림(1124)
                if st <= t < en:
                    a = ease((t - st) / 0.12) * (1 - ease((t - (en - 0.12)) / 0.12))
                    ci = cap_pop(l["cap"], t - l["start"], l["dur"])
                    y = SUB_TOP + (SUB_BOT - SUB_TOP - ci.size[1]) / 2 + 4
                    paste_alpha(frame, ci, (CAP_X, y), a)
            if t >= EV["S1"]:
                k = ease((t - EV["S1"]) / 0.3)
                frame.alpha_composite(bani_at(t), (int(bpos[0] - 420 * (1 - k)), bpos[1]))
            return frame.convert("RGB")

        if PREVIEW:
            pdir = os.path.join(HERE, "preview"); os.makedirs(pdir, exist_ok=True)
            for ts in sorted(float(x) for x in PREVIEW.split(",")):
                HOOK.r = None
                render(ts).save(os.path.join(pdir, f"t{ts:05.2f}.png"))
            print("preview saved"); return
        nf = int(math.ceil(total * FPS))
        CH = os.environ.get("CHUNK")                     # 1124: 한 번에 다 못 돌릴 때 "a,b" 프레임 구간만 조각(_build/part_*.mp4)으로 렌더 → 이어 붙인 뒤 audio로 소리 입힘
        if CH:
            fa, fb = (int(x) for x in CH.split(",")); fb = min(fb, nf)
            part = os.path.join(WORK, f"part_{fa:05d}.mp4")
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                   "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-b:v", "10M", "-maxrate", "14M",
                                   "-bufsize", "20M", "-pix_fmt", "yuv420p", "-profile:v", "high", part], stdin=subprocess.PIPE)
            for fi in range(fa, fb): ff.stdin.write(render(fi / FPS).tobytes())
            ff.stdin.close(); ff.wait(); print("part", fa, fb, "of", nf); return
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-b:v", "10M", "-maxrate", "14M",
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
    # 효과음: 보닛 두드림 "퉁·퉁" (직접 합성 — 낮은 울림 + 짧은 타격음, 외부 음원 아님)
    _rs = np.random.default_rng(7)
    for th in KNOCKS:
        n = int(0.28 * sr); tt = np.arange(n) / sr
        body = np.sin(2 * np.pi * (150 * tt - 55 * tt ** 2 / 0.56)) * np.exp(-tt / 0.07)
        ring = 0.35 * np.sin(2 * np.pi * 310 * tt) * np.exp(-tt / 0.04)
        click = 0.5 * _rs.standard_normal(n) * np.exp(-tt / 0.006)
        th_s = (body + ring + click).astype(np.float32); th_s *= 0.62 / np.max(np.abs(th_s))
        i0 = int(th * sr); track[i0:i0 + n] += th_s[:len(track) - i0]
    for (g0, gd) in GLITCH:                              # 화면 고장 "지지직"(직접 합성: 끊기는 잡음 + 낮은 전기음)
        n = int(gd * sr); tt = np.arange(n) / sr
        gate = (np.sin(2 * np.pi * 23 * tt) > -0.2) * (np.sin(2 * np.pi * 7.5 * tt + 1) > -0.6)
        gs = (_rs.standard_normal(n) * 0.5 + np.sign(np.sin(2 * np.pi * 58 * tt)) * 0.35 + np.sin(2 * np.pi * (900 + 700 * np.sin(2 * np.pi * 9 * tt)) * tt) * 0.2) * gate
        gs = (gs * np.minimum(1, tt / 0.01) * np.minimum(1, (gd - tt) / 0.05)).astype(np.float32); gs *= 0.34 / np.max(np.abs(gs))
        i0 = int(g0 * sr); track[i0:i0 + n] += gs[:len(track) - i0]
    for l in lines:                                      # 아이콘 효과음
        if l["i"] in ICONS:
            fx = icon_fx.sfx(sr, ICONS[l["i"]]) * ICON_SFX_GAIN; i0 = int((l["start"] + ICON_LEAD) * sr); fx = fx[:len(track) - i0]
            track[i0:i0 + len(fx)] += fx
    def addfx(t0, x, g):
        i0 = int(t0 * sr); x = (x * g)[:max(0, len(track) - i0)]; track[i0:i0 + len(x)] += x
    def scratch():
        n = int(0.32 * sr); tt = np.arange(n) / sr; f = 1400 - 1100 * tt / 0.32
        x = np.sin(2 * np.pi * np.cumsum(f) / sr) * 0.35 + np.random.default_rng(3).standard_normal(n) * 0.25
        return (x * np.exp(-tt * 6)).astype(np.float32)
    def rewind_s(dur):
        n = int(dur * sr); tt = np.arange(n) / sr; f = 300 + 1500 * tt / dur
        x = np.sin(2 * np.pi * np.cumsum(f) / sr) * (0.5 + 0.5 * np.sin(2 * np.pi * 28 * tt)) * 0.25
        return (x * np.minimum(1, (dur - tt) / 0.05)).astype(np.float32)
    e = EV
    for t0, x, g in [(0.15, MD.sfx("pop"), 0.7), (0.2, MD.sfx("type"), 1.0), (1.4, MD.sfx("whoosh"), 0.8), (2.85, MD.sfx("bonk"), 1.0),
                     (e["S1"], MD.sfx("whoosh"), 0.5)] + [(e["S1"] + 0.6 + j * 0.25, MD.sfx("pop"), 0.5) for j in range(3)] + [
                     (e["S2"] + 0.2, MD.sfx("pop"), 0.6), (e["FRZ"], scratch(), 1.0), (e["S3"] + 0.2, MD.sfx("pop"), 0.6),
                     (e["RW0"], rewind_s(e["RW1"] - e["RW0"]), 1.0), (e["RW1"], MD.sfx("ding"), 0.4)] + [
                     (e["E"] + 0.3 + i * 0.45 + 0.3, MD.sfx("tick"), 0.6) for i in range(3)]:
        addfx(t0, x, g)
    track = np.clip(track, -0.97, 0.97)
    sf.write(NARR_WAV, track, sr)
    sp = np.concatenate(speech) * (0.89 / pk)
    ndb = 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    bgm = (sorted(glob.glob(os.path.join(HERE, "*bgm.mp3"))) or sorted(glob.glob(os.path.join(UP, "*bgm.mp3"))) or [None])[0]
    if bgm:
        probe = os.path.join(WORK, "bgm_probe.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bgm, "-t", str(total), "-ac", "1", "-ar", str(sr), probe], check=True)
        b, _ = sf.read(probe)
        gain = (ndb - BGM_BELOW_DB) - 20 * math.log10(np.sqrt(np.mean(b ** 2)) + 1e-9)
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
    json.dump({"events": EV, "total": total, "scenes": [{"id": s["sc"]["id"], "start": s["start"], "end": s["end"]} for s in tl],
               "lines": [{k: l[k] for k in ("seg", "start", "dur", "cap")} for l in lines]},
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    print("done", OUT)

if __name__ == "__main__":
    main()

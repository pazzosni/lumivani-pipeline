# -*- coding: utf-8 -*-
"""
build_1014.py — LUMIVANI 숏폼 1014-01 「오늘 확인할 아이폰 개인정보 설정 3가지」 조립 스크립트
(build_1012·1013 기반 — 레이아웃·자막·배지·요약 카드·오디오 규칙 동일)

연출: 설명서형(STEP 1·2·3) — 화면 UI형
  - 책상 위 휴대폰 한 장면(같은 위치의 2장: base 꺼진 화면 / on 켜진 흰 화면)
  - 화면 속 'Privacy' 설정 카드는 이 스크립트가 영상 해상도로 직접 그림
    (아이폰 실제 화면·애플 로고·iOS 디자인 흉내 아님 — LUMIVANI 스타일, 앱 이름은 가상)
  - 훅: 화면이 켜지며 설정 3줄(Location·Photos·Tracking)이 주황 → 청록 체크(결과 먼저)
  - STEP 1: 위치 선택 점 Always → While Using the App
  - STEP 2: 사진 'All photos' → 'Some photos'(격자 3장만 남김)
  - STEP 3: 'Allow Apps to Request to Track' 스위치 끔
  - 요약 카드 → 엔딩(3줄 모두 체크) → 저장 유도
  - 화면 글자는 하단 자막 + 왼쪽 위 STEP 배지만(태그·큰 핵심어 없음, 2026-10-14 규칙)

FX = True 이면 연출 강화 시험본(build_1013_fx.py 연출 이식 — 결과 1014-01_final_test.mp4):
  E19 0초부터 움직이는 훅 / E16 문장마다 구도 변화(설정 줄 → 세부 화면 → 화면 전체)
  E20 휩 전환 + 모션 블러 / E21 청록 와이프 / E24 종이 카드 + 도장 / E23 깊이 패럴랙스
  (E25 타이핑·E17 핵심어·태그·주황 테두리·프레임 브레이크·효과음은 쓰지 않음)

레이아웃: 1080x1920 / 상단 바 0~450 영어 제목 / 영상 영역 450~1608 (1080x1158) / 하단 바 로고 이미지
오디오: 나레이션 Kokoro af_heart(문장 사이 0.65초 쉼) + BGM 일정 음량(덕킹 없음, 나레이션보다 12dB 낮게), 끝 1.5초 페이드아웃
사용법: python build_1014.py   (같은 폴더에 1014-01_base.png·1014-01_on.png, *bgm.mp3, LUMIVANI_background.png,
        Inter 폰트(윈도우 설치 또는 같은 폴더), kokoro 모델은 ../kokoro 폴더)
        시험본은 python build_1014_fx.py (깊이 모델 depth_anything_v2_vits.onnx — 같은 폴더 또는 ../models, pip install onnxruntime)
미리보기: PREVIEW="1.0,6.3" python build_1014.py → preview 폴더에 그 시점 프레임만 저장
소리만 다시: python build_1014.py audio → 영상은 그대로 두고 나레이션+BGM만 다시 섞음(몇 초)
※ 로고·BGM 파일이 없으면 검토용으로 임시 로고 바·BGM 없이 만듦(경고 출력)
"""
import os, sys, glob, math, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FX = False                       # build_1014_fx.py 에서는 True

HERE = os.path.dirname(os.path.abspath(__file__))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(errors="replace")
    except Exception: pass
AUDIO_ONLY = len(sys.argv) > 1 and sys.argv[1].lower() == "audio"
EP = "1014-01"
OUT = os.path.join(HERE, f"{EP}_final_test.mp4" if FX else f"{EP}_final.mp4")
RAW = os.path.join(HERE, "video_noaudio_fx.mp4" if FX else "video_noaudio.mp4")
NARR_WAV = os.path.join(HERE, "narration_fx.wav" if FX else "narration.wav")
W, H = 1080, 1920
S = W / 720
def P(v): return int(round(v * S))
TOP, AREA_H = P(300), P(772)
AREA_W = W
FPS = 30
TITLE = "3 IPHONE PRIVACY SETTINGS|TO CHECK TODAY"
ACCENT = (64, 205, 190)
def _find_font(name):
    """Inter 폰트 찾기 — 이 폴더 → 영상작업\\fonts → 영상작업 → 윈도우 설치 폰트 → 다른 편 폴더(3·4번 등) 순서.
    (2026-10-14 PC에서 FileNotFoundError: 새 편 폴더에 폰트를 안 넣었고 윈도우에도 설치 안 돼 있었음)"""
    up = os.path.dirname(HERE)
    dirs = [HERE, os.path.join(up, "fonts"), up, "/usr/share/fonts/opentype/inter",
            os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"), r"C:\Windows\Fonts"]
    dirs += sorted(d for d in glob.glob(os.path.join(up, "*")) if os.path.isdir(d) and d != HERE)
    for d in dirs:
        p = os.path.join(d, name)
        if os.path.exists(p):
            if d != HERE and "Fonts" not in d and "fonts" not in d:
                print(f"※ {name}: 이 폴더에 없어 '{os.path.basename(d)}' 폴더의 파일을 씁니다")
            return p
    raise FileNotFoundError(f"{name} 폰트가 없습니다 — 영상작업\\fonts 폴더(또는 이 폴더)에 Inter-Bold.otf·Inter-ExtraBold.otf를 넣으세요")
FONT_B = _find_font("Inter-Bold.otf")
FONT_XB = _find_font("Inter-ExtraBold.otf")
TTS = os.environ.get("TTS", "kokoro")
if TTS == "kokoro":
    try:
        import kokoro_onnx  # noqa: F401
    except ImportError:
        print("kokoro_onnx 없음 → python -m pip install kokoro-onnx soundfile 로 설치하세요. (TTS=edge로 진행을 시도합니다)")
        TTS = "edge"
VOICE = "af_heart"
EDGE_VOICE = "en-US-AriaNeural"
LEAD, PAUSE = 0.25, 0.65
HOOK_STACK = False               # 훅 두 문장이 길어 문장마다 교체
BGM_BELOW_DB = 12.0
BGM_START = 0.0                  # Mixkit 「Driving Ambition」 — 곡 처음부터

# ---- 연출 강화 설정(FX일 때만) ----
PAR_AMP = 30.0       # E23 입체 이동 세기
BLUR_MIN = 7.0       # E20 모션 블러가 켜지는 최소 속도(px/프레임)
SLOW_DOWN = 1.40     # 같은 STEP 안에서 세부 화면으로 내려가는 시간(초) — 0.42초 휩은 어지러워 늘림(2026-10-14)
SLOW_OUT = 0.75      # 구간 끝 화면 전체로 물러나는 시간(초)

# ---------------- 이미지 (원본 2048 좌표, 2026-10-14 실측) ----------------
SRC = 2048
SCR = (796, 525, 1252, 1521)     # 켜진 화면(흰 부분)
SCR_R = 62                       # 화면 모서리 둥글기
ISL = (955, 537, 1093, 578)      # 화면 위 카메라 컷아웃
MON_OUT = (774, 508, 1274, 1545) # 휴대폰 바깥 테두리 — 깊이 고정 영역
MON_BOX = (730, 465, 1318, 1590) # 휴대폰 주변(켜진 화면 빛 포함) — 이 안만 on 이미지 사용
STAR = (1928, 1930, 36)          # base 오른쪽 아래 ✦ (중심 x, y, 반지름)

def _clone_patch(img, cx, cy, r, dx, dy=0):
    """✦ 자리를 (dx,dy)만큼 떨어진 곳의 책상 결로 덮음 — 가장자리는 부드럽게, 밝기는 주변에 맞춤."""
    R = r + 14
    ys, xs = np.mgrid[cy - R:cy + R, cx - R:cx + R]
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    a = np.clip((r + 12 - d) / 12, 0, 1)[..., None]
    dst = img[cy - R:cy + R, cx - R:cx + R].astype(np.float32)
    src = img[cy - R + dy:cy + R + dy, cx - R + dx:cx + R + dx].astype(np.float32)
    ring = (d > r + 2) & (d < r + 12)
    src = src + (dst[ring].mean(axis=0) - src[ring].mean(axis=0))
    img[cy - R:cy + R, cx - R:cx + R] = np.clip(src * a + dst * (1 - a), 0, 255).astype(np.uint8)
    return img

def load_images():
    import cv2
    def rd(k):
        im = Image.open(os.path.join(HERE, f"{EP}_{k}.png")).convert("RGB")
        if im.size != (SRC, SRC): im = im.resize((SRC, SRC), Image.Resampling.LANCZOS)
        return np.asarray(im).copy()
    base, on = rd("base"), rd("on")
    base = _clone_patch(base, STAR[0], STAR[1], STAR[2], 0, -120)
    # 책상·소품은 모두 base, 휴대폰 주변만 on → 화면이 켜져도 책상 결이 흔들리지 않고 on의 ✦도 안 쓰임
    m = np.zeros(base.shape[:2], np.float32)
    x0, y0, x1, y1 = MON_BOX
    m[y0:y1, x0:x1] = 1
    m = cv2.GaussianBlur(m, (0, 0), 14)[..., None]
    on_c = (on * m + base * (1 - m)).astype(np.uint8)
    # 화면 마스크: 둥근 사각형 화면 - 카메라 컷아웃 (컷아웃은 실제 이미지가 그대로 보임)
    sm = Image.new("L", (SRC, SRC), 0)
    dm = ImageDraw.Draw(sm)
    dm.rounded_rectangle(SCR, radius=SCR_R, fill=255)
    dm.rounded_rectangle((ISL[0] - 3, ISL[1] - 3, ISL[2] + 3, ISL[3] + 3), radius=(ISL[3] - ISL[1]) // 2 + 3, fill=0)
    sm = sm.filter(ImageFilter.GaussianBlur(1.0))
    return {"base": Image.fromarray(base), "on": Image.fromarray(on_c)}, sm, base

IMG, SCRMASK, BASE_NP = load_images()

def load_depth(base):
    """E23: 깊이 지도(0=멀리, 1=가까이). 휴대폰은 한 평면으로 고정 → 화면 UI는 흔들리지 않고 주변만 입체 이동."""
    cands = [os.environ.get("DEPTH_MODEL", ""), os.path.join(HERE, "depth_anything_v2_vits.onnx"),
             os.path.join(HERE, "..", "models", "depth_anything_v2_vits.onnx")]
    path = next((c for c in cands if c and os.path.exists(c)), None)
    if not path:
        print("※ 깊이 모델(depth_anything_v2_vits.onnx)이 없어 E23 패럴랙스는 빼고 만듭니다")
        return None, 0.0
    try:
        import onnxruntime as ort
    except ImportError:
        print("※ onnxruntime 없음(python -m pip install onnxruntime) — E23 패럴랙스는 빼고 만듭니다")
        return None, 0.0
    import cv2
    sess = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
    inp = cv2.resize(base, (518, 518), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    inp = ((inp - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = sess.run(None, {sess.get_inputs()[0].name: inp})[0].squeeze().astype(np.float32)
    d = cv2.resize(d, (SRC, SRC), interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    d = cv2.GaussianBlur(d, (0, 0), 10)
    x0, y0, x1, y1 = SCR
    dmon = float(np.median(d[y0:y1, x0:x1]))
    m = np.zeros_like(d); x0, y0, x1, y1 = MON_OUT
    m[y0:y1, x0:x1] = 1.0
    m = cv2.GaussianBlur(m, (0, 0), 6)
    m = np.maximum(m, (np.pad(np.ones((y1 - y0, x1 - x0), np.float32), ((y0, SRC - y1), (x0, SRC - x1)))))
    d = d * (1 - m) + dmon * m
    print(f"깊이 지도 준비 완료 (휴대폰 깊이 {dmon:.2f})")
    return d.astype(np.float32), dmon

DEPTH, DMON = load_depth(BASE_NP) if FX else (None, 0.0)

# ---------------- 나레이션 ----------------
SCRIPT = {
    "hook":  [("Your iPhone apps may know more than you think.", "Your iPhone apps may *know more* than you think."),
              ("Check these 3 settings in Privacy and Security.", "Check these *3 settings* in *Privacy & Security*.")],
    "s1":    [("Step one. Check Location Services.", "Check *Location Services*."),
              ("Choose While Using the App, not Always.", "Choose *While Using the App*, not Always.")],
    "s2":    [("Step two. Check photo access.", "Check *photo access*."),
              ("Share only the photos they need, not your whole library.", "Share *only the photos they need*, not your whole library.")],
    "s3":    [("Step three. Check Tracking.", "Check *Tracking*."),
              ("Turn off Allow Apps to Request to Track.", "Turn off *Allow Apps to Request to Track*.")],
    "sum":   [("Location.", None), ("Photos.", None), ("Tracking.", None)],
    "end":   [("Check these 3 today, and your apps get only what they need.",
               "Check these 3 today, and your apps get *only what they need*.")],
    "cta":   [("Save this for later.", "*Save this* for later.")],
}
ORDER = ["hook", "s1", "s2", "s3", "sum", "end", "cta"]
SEG_LEAD = {"hook": 0.0, "s1": 0.15, "s2": 0.15, "s3": 0.15, "sum": 0.45, "end": 0.4, "cta": 0.0}
SEG_PAUSE = {"sum": 0.4}
SEG_EXTRA = {"s1": 0.30, "s2": 0.30, "s3": 0.30} if FX else {}   # E16: 구간 끝 '화면 전체' 확인 시간
TAIL = 1.6

def _edge_say(txt, path_wav):
    import asyncio, edge_tts
    mp3 = path_wav[:-4] + ".mp3"
    async def go(): await edge_tts.Communicate(txt, EDGE_VOICE).save(mp3)
    asyncio.run(go())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "24000", path_wav], check=True)

def tts_all():
    import soundfile as sf
    if TTS == "kokoro":
        from kokoro_onnx import Kokoro
        kdir = os.environ.get("KOKORO_DIR", HERE)
        if not os.path.exists(os.path.join(kdir, "kokoro-v1.0.onnx")):
            kdir = os.path.join(HERE, "..", "kokoro")
        k = Kokoro(os.path.join(kdir, "kokoro-v1.0.onnx"), os.path.join(kdir, "voices-v1.0.bin"))
    clips = {}
    os.makedirs(os.path.join(HERE, "narr"), exist_ok=True)
    for seg in ORDER:
        for i, (txt, _) in enumerate(SCRIPT[seg]):
            if TTS == "kokoro":
                s, sr = k.create(txt, voice=VOICE, speed=1.0, lang="en-us")
            else:
                tmpw = os.path.join(HERE, "narr", f"_{seg}_{i}.wav")
                _edge_say(txt, tmpw)
                s, sr = sf.read(tmpw, dtype="float32")
            s = np.asarray(s, dtype=np.float32)
            idx = np.where(np.abs(s) > 0.01)[0]
            s = s[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
            sf.write(os.path.join(HERE, "narr", f"{seg}_{i}.wav"), s, sr)
            clips[(seg, i)] = (s, sr)
    return clips

def load_clips():
    """PREVIEW·audio 반복용: narr 폴더에 이미 만든 wav가 있으면 재사용."""
    import soundfile as sf
    clips = {}
    for seg in ORDER:
        for i in range(len(SCRIPT[seg])):
            p = os.path.join(HERE, "narr", f"{seg}_{i}.wav")
            if not os.path.exists(p): return None
            s, sr = sf.read(p, dtype="float32"); clips[(seg, i)] = (s, sr)
    return clips

# ---------------- 타임라인 ----------------
def build_timeline(clips):
    t = LEAD
    segs, lines = {}, []
    for seg in ORDER:
        t += SEG_LEAD[seg]
        seg_start = 0.0 if seg == "hook" else t - SEG_LEAD[seg]
        L = []
        for i, (txt, cap) in enumerate(SCRIPT[seg]):
            s, sr = clips[(seg, i)]
            d = len(s) / sr
            L.append({"seg": seg, "i": i, "start": t, "dur": d, "cap": cap, "txt": txt})
            t += d + SEG_PAUSE.get(seg, PAUSE)
        t += SEG_EXTRA.get(seg, 0.0)
        segs[seg] = {"start": seg_start, "lines": L}
        lines += L
    total = lines[-1]["start"] + lines[-1]["dur"] + TAIL
    for a, b in zip(ORDER, ORDER[1:]):
        segs[a]["end"] = segs[b]["start"]
    segs[ORDER[-1]]["end"] = total
    return segs, lines, total

# ---------------- 카메라 (원본 2048 좌표) ----------------
ASP = AREA_W / AREA_H
def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def clamp01(x): return min(1.0, max(0.0, x))
def ease_out(x): x = clamp01(x); return 1 - (1 - x) ** 3
def ease_whip(x):
    x = clamp01(x)
    return 16 * x ** 5 if x < 0.5 else 1 - (-2 * x + 2) ** 5 / 2
EASES = {"lin": clamp01, "fast": ease, "out": ease_out, "whip": ease_whip}

def rect_of(cam):
    cx, cy, h = cam
    w = h * ASP
    x0, y0 = cx - w / 2, cy - h / 2
    x0 = min(max(0, x0), SRC - w); y0 = min(max(0, y0), SRC - h)
    return (x0, y0, x0 + w, y0 + h)

def lerp_cam(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k,
            math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * k))

def view_r(img_key, r):
    return IMG[img_key].resize((AREA_W, AREA_H), Image.Resampling.LANCZOS, box=r)

def blend(a, b, k):
    if k <= 0: return a
    if k >= 1: return b
    return Image.blend(a, b, k)

# 화면 UI 좌표: 화면 폭 = 1000단위
SW, SH = SCR[2] - SCR[0], SCR[3] - SCR[1]
UPX = SW / 1000                              # 1단위 = UPX 원본 px
UNITS_H = SH / UPX                           # 화면 높이(단위) ≈ 2184
def u2src(x, y): return (SCR[0] + x * UPX, SCR[1] + y * UPX)

def cam_box(box, w_px=None, h_px=None, top_px=None):
    """화면 UI의 단위 상자 box가 영상 영역에서 폭 w_px(또는 높이 h_px)를 차지하고, 상자 윗변이 top_px에 오도록."""
    x0, y0 = u2src(box[0], box[1]); x1, y1 = u2src(box[2], box[3])
    s = w_px / (x1 - x0) if w_px else h_px / (y1 - y0)
    h = AREA_H / s
    cy = y0 - top_px / s + h / 2 if top_px is not None else (y0 + y1) / 2
    return ((x0 + x1) / 2, cy, h)

FULL = (1024, 1024, 2048)
FULL_PUSH = (1024, 1030, 1900)

# ---------------- 화면 UI 레이아웃 (단위) ----------------
ROW_Y = (380, 572, 764)
ROW_H = 168
DET = (50, 975, 950, 2120)        # 세부 화면 카드
SCREEN_BOX = (0, 0, 1000, UNITS_H)
ROWS_BOX = (50, 150, 950, ROW_Y[2] + ROW_H)
def row_box(i): return (50, ROW_Y[i], 950, ROW_Y[i] + ROW_H)

SCR_FULL_A = cam_box(SCREEN_BOX, h_px=860, top_px=80)
SCR_FULL_B = cam_box(SCREEN_BOX, h_px=900, top_px=64)
END_A = cam_box(SCREEN_BOX, h_px=830, top_px=96)
END_B = cam_box(SCREEN_BOX, h_px=870, top_px=80)
ROWS_A = cam_box(ROWS_BOX, w_px=880, top_px=110)      # 기준본 문장 1: 제목+설정 3줄
ROWS_B = cam_box(ROWS_BOX, w_px=905, top_px=104)
DET_A = cam_box(DET, h_px=760, top_px=120)            # 문장 2: 세부 화면(아래 자막과 안 겹치게)
DET_B = cam_box(DET, h_px=790, top_px=112)
def ROW_A(i): return cam_box(row_box(i), w_px=960, top_px=290)   # 시험본 문장 1: 해당 줄 크게(위 제목·앞 줄은 보이게)
def ROW_B(i): return cam_box(row_box(i), w_px=990, top_px=286)
HOOK0 = cam_box(ROWS_BOX, w_px=470, top_px=330)                    # 시험본 첫 프레임 — 이미 다가가는 중

# ---------------- 색 ----------------
SCREEN_BG = (244, 246, 248)
TXT = (28, 33, 38)
MUTED = (122, 131, 140)
LINE = (222, 227, 231)
SOFT = (238, 241, 244)
TEAL_D = (18, 138, 126)
TEAL_L = (224, 246, 242)
AMB = (196, 120, 12)          # 주황 글자(흰 바탕에서 읽히게 진하게)
AMB_L = (255, 240, 214)
GRAYBAR = (196, 204, 211)
DARK = (52, 60, 68)
WHITE = (255, 255, 255)
INK = (12, 20, 22)
UW = 1500
PX = UW / 1000
UH = int(round(UNITS_H * PX))

_fc = {}
def F(path, size):
    key = (path, int(size))
    if key not in _fc: _fc[key] = ImageFont.truetype(path, max(6, int(size)))
    return _fc[key]

def mix(c, bg, a):
    a = clamp01(a)
    return tuple(int(round(bg[i] + (c[i] - bg[i]) * a)) for i in range(3))

class Cv:
    """단위 좌표로 그리는 캔버스 (1단위 = k px)."""
    def __init__(self, w_u, h_u, k=PX, bg=(0, 0, 0, 0)):
        self.k = k
        self.img = Image.new("RGBA", (int(round(w_u * k)), int(round(h_u * k))), bg)
        self.d = ImageDraw.Draw(self.img)
    def p(self, v): return v * self.k
    def rr(self, x0, y0, x1, y1, r, fill=None, outline=None, width=0):
        self.d.rounded_rectangle((self.p(x0), self.p(y0), self.p(x1), self.p(y1)), radius=self.p(r),
                                 fill=fill, outline=outline, width=max(0, int(round(self.p(width)))))
    def circ(self, cx, cy, r, fill=None, outline=None, width=0):
        self.d.ellipse((self.p(cx - r), self.p(cy - r), self.p(cx + r), self.p(cy + r)), fill=fill, outline=outline,
                       width=max(0, int(round(self.p(width)))))
    def text(self, x, y, s, size, fill, bold=False, anchor="la"):
        self.d.text((self.p(x), self.p(y)), s, font=F(FONT_XB if bold else FONT_B, self.p(size)), fill=fill, anchor=anchor)
    def tlen(self, s, size, bold=False):
        return F(FONT_XB if bold else FONT_B, self.p(size)).getlength(s) / self.k
    def line(self, pts, fill, width):
        self.d.line([(self.p(x), self.p(y)) for x, y in pts], fill=fill, width=max(1, int(round(self.p(width)))), joint="curve")
    def poly(self, pts, fill):
        self.d.polygon([(self.p(x), self.p(y)) for x, y in pts], fill=fill)

# --- 일반 아이콘(특정 서비스·OS 아이콘 아님) ---
def icon_shield(c, cx, cy, s, col, check=None):
    pts = [(cx, cy - s * 0.55), (cx + s * 0.45, cy - s * 0.38), (cx + s * 0.42, cy + s * 0.08),
           (cx, cy + s * 0.55), (cx - s * 0.42, cy + s * 0.08), (cx - s * 0.45, cy - s * 0.38)]
    c.poly(pts, col)
    if check:
        check_mark(c, cx, cy, s * 0.42, check)

def icon_pin(c, cx, cy, s, col):
    c.circ(cx, cy - s * 0.12, s * 0.34, fill=col)
    c.poly([(cx - s * 0.28, cy + s * 0.02), (cx + s * 0.28, cy + s * 0.02), (cx, cy + s * 0.48)], col)
    c.circ(cx, cy - s * 0.12, s * 0.13, fill=WHITE)

def icon_photo(c, cx, cy, s, col):
    c.rr(cx - s * 0.42, cy - s * 0.34, cx + s * 0.42, cy + s * 0.34, s * 0.09, outline=col, width=s * 0.09)
    c.circ(cx + s * 0.16, cy - s * 0.12, s * 0.08, fill=col)
    c.poly([(cx - s * 0.32, cy + s * 0.24), (cx - s * 0.08, cy - s * 0.04), (cx + s * 0.08, cy + s * 0.12),
            (cx + s * 0.18, cy + s * 0.04), (cx + s * 0.32, cy + s * 0.24)], col)

def icon_target(c, cx, cy, s, col, bg):
    c.circ(cx, cy, s * 0.42, fill=col)
    c.circ(cx, cy, s * 0.29, fill=bg)
    c.circ(cx, cy, s * 0.16, fill=col)

def check_mark(c, cx, cy, r, col):
    c.line([(cx - 0.44 * r, cy + 0.03 * r), (cx - 0.12 * r, cy + 0.36 * r), (cx + 0.46 * r, cy - 0.32 * r)], col, 0.26 * r)

def app_icon(c, x, y, s, col, kind):
    """가상 앱 아이콘 — 단색 둥근 사각형 + 단순 기호."""
    c.rr(x, y, x + s, y + s, s * 0.24, fill=col)
    cx, cy = x + s / 2, y + s / 2
    if kind == "map":
        c.poly([(cx - s * 0.26, cy + s * 0.22), (cx, cy - s * 0.28), (cx + s * 0.26, cy + s * 0.22), (cx, cy + s * 0.08)], WHITE)
    elif kind == "bag":
        c.rr(cx - s * 0.26, cy - s * 0.12, cx + s * 0.26, cy + s * 0.28, s * 0.06, fill=WHITE)
        c.line([(cx - s * 0.12, cy - s * 0.1), (cx - s * 0.12, cy - s * 0.22), (cx + s * 0.12, cy - s * 0.22), (cx + s * 0.12, cy - s * 0.1)], WHITE, s * 0.06)
    else:  # sun
        c.circ(cx, cy, s * 0.18, fill=WHITE)
        for k in range(8):
            a = k * math.pi / 4
            c.line([(cx + math.cos(a) * s * 0.26, cy + math.sin(a) * s * 0.26), (cx + math.cos(a) * s * 0.34, cy + math.sin(a) * s * 0.34)], WHITE, s * 0.05)

ROWS = [("Location", ("Always", "While Using")), ("Photos", ("All photos", "Some photos")), ("Tracking", ("On", "Off"))]
ICON_BG = [(226, 238, 252), (252, 232, 240), (236, 232, 252)]
ICON_FG = [(52, 120, 220), (214, 76, 128), (112, 86, 214)]

def draw_rows(c, st):
    a_all = st["ui"]
    # 머리말
    sk = st["shield"]
    icon_shield(c, 100, 222, 92, mix(mix(ACCENT, GRAYBAR, sk), SCREEN_BG, a_all), check=mix(INK, WHITE, sk) if sk > 0.3 else None)
    c.text(168, 226, "Privacy", 84, mix(TXT, SCREEN_BG, a_all), bold=True, anchor="lm")
    c.text(170, 300, "What your apps can use", 40, mix(MUTED, SCREEN_BG, a_all), anchor="lm")
    for i, (name, (bad, good)) in enumerate(ROWS):
        a = st["rows"][i] * a_all
        if a <= 0: continue
        x0, y0, x1, y1 = row_box(i)
        y0 += 14 * (1 - st["rows"][i]); y1 = y0 + ROW_H
        hl = st["hl"][i]
        c.rr(x0, y0, x1, y1, 40, fill=mix(WHITE, SCREEN_BG, a), outline=mix(mix(ACCENT, LINE, hl), SCREEN_BG, a), width=3 + 5 * hl)
        cy = (y0 + y1) / 2
        c.circ(140, cy, 54, fill=mix(ICON_BG[i], WHITE, a))
        if i == 0: icon_pin(c, 140, cy, 64, mix(ICON_FG[i], WHITE, a))
        elif i == 1: icon_photo(c, 140, cy, 72, mix(ICON_FG[i], WHITE, a))
        else: icon_target(c, 140, cy, 72, mix(ICON_FG[i], WHITE, a), mix(ICON_BG[i], WHITE, a))
        c.text(222, cy, name, 58, mix(TXT, WHITE, a), bold=True, anchor="lm")
        k = st["fix"][i]
        # 상태 칩: 주황(문제) → 청록 체크(해결) — 바뀌는 순간 살짝 커짐
        for txt, col, bgc, wgt in ((bad, AMB, AMB_L, 1 - k), (good, TEAL_D, TEAL_L, k)):
            if wgt <= 0.01: continue
            tw = c.tlen(txt, 40, True)
            chk = 46 if col == TEAL_D else 0
            pw = tw + 56 + chk
            bump = 1 + 0.08 * math.sin(math.pi * clamp01(k)) if col == TEAL_D else 1
            px1 = 912; px0 = px1 - pw * bump; ph = 76 * bump
            fillc = mix(mix(bgc, WHITE, wgt), WHITE, a)
            c.rr(px0, cy - ph / 2, px1, cy + ph / 2, ph / 2, fill=fillc)
            tx = px0 + 28 * bump
            if chk:
                c.circ(tx + 18, cy, 19, fill=mix(mix(ACCENT, WHITE, wgt), WHITE, a))
                if wgt > 0.4: check_mark(c, tx + 18, cy, 19, mix(INK, ACCENT, wgt))
                tx += chk
            c.text(tx, cy + 1, txt, 40, mix(mix(col, fillc, wgt), WHITE, a), bold=True, anchor="lm")

def det_card(c, a):
    x0, y0, x1, y1 = DET
    c.rr(x0, y0, x1, y1, 44, fill=mix(WHITE, SCREEN_BG, a), outline=mix(LINE, SCREEN_BG, a), width=3)

def det_head(c, title, a, icon_fn=None):
    x0, y0, x1, y1 = DET
    c.text(x0 + 50, y0 + 74, title, 56, mix(TXT, WHITE, a), bold=True, anchor="lm")
    c.line([(x0 + 4, y0 + 148), (x1 - 4, y0 + 148)], mix(LINE, WHITE, a), 3)

def app_line(c, y, name, sub, col, kind, a, right=None):
    x0 = DET[0]
    app_icon(c, x0 + 50, y - 50, 100, mix(col, WHITE, a), kind)
    c.text(x0 + 184, y - 18, name, 48, mix(TXT, WHITE, a), bold=True, anchor="lm")
    if sub: c.text(x0 + 186, y + 34, sub[0], 36, mix(sub[1], WHITE, a), anchor="lm")

def draw_loc(c, st, a):
    det_head(c, "Location", a)
    y0 = DET[1]
    app_line(c, y0 + 270, "City Guide", ("Uses your location", MUTED), (52, 120, 220), "map", a)
    c.line([(DET[0] + 4, y0 + 380), (DET[2] - 4, y0 + 380)], mix(LINE, WHITE, a), 3)
    opts = ["Never", "While Using the App", "Always"]
    oy = [y0 + 490, y0 + 640, y0 + 790]
    k = st["loc"]
    sel_y = oy[2] + (oy[1] - oy[2]) * ease(k)
    selc = mix(TEAL_D, AMB, k)
    # 선택 줄 배경
    c.rr(DET[0] + 24, sel_y - 62, DET[2] - 24, sel_y + 62, 30, fill=mix(mix(TEAL_L, AMB_L, k), WHITE, a))
    for i, (o, y) in enumerate(zip(opts, oy)):
        c.circ(DET[0] + 100, y, 30, fill=mix(WHITE, WHITE, a), outline=mix(GRAYBAR, WHITE, a), width=5)
        c.text(DET[0] + 160, y + 1, o, 46, mix(TXT, WHITE, a), bold=(i == 1 and k > 0.5) or (i == 2 and k < 0.5), anchor="lm")
    c.circ(DET[0] + 100, sel_y, 30, fill=mix(selc, WHITE, a))
    c.circ(DET[0] + 100, sel_y, 12, fill=WHITE)
    n = ease((k - 0.55) / 0.45)
    if n > 0:
        c.text(DET[0] + 52, y0 + 960, "Only while the app is open", 40, mix(TEAL_D, WHITE, a * n), bold=True, anchor="lm")

TILE_COLS = [((255, 214, 170), (240, 150, 110)), ((180, 220, 250), (90, 150, 210)), ((200, 236, 200), (110, 180, 120)),
             ((250, 220, 236), (220, 130, 170)), ((236, 230, 200), (190, 170, 110)), ((210, 214, 250), (120, 130, 220)),
             ((190, 236, 232), (80, 170, 160)), ((255, 236, 190), (230, 170, 70)), ((226, 210, 240), (160, 120, 200)),
             ((200, 226, 214), (100, 160, 130)), ((250, 206, 200), (210, 110, 100)), ((214, 230, 246), (120, 160, 200))]
KEEP = (0, 5, 10)
DROP_ORDER = (1, 2, 3, 4, 6, 7, 8, 9, 11)
def draw_pho(c, st, a):
    det_head(c, "Photos", a)
    y0 = DET[1]
    k = st["pho"]
    app_line(c, y0 + 270, "Snap Shop", None, (214, 76, 128), "bag", a)
    # 접근 칩
    for txt, col, bgc, wgt in (("All photos", AMB, AMB_L, 1 - ease(k * 1.6)), ("Some photos", TEAL_D, TEAL_L, ease(k * 1.6))):
        if wgt <= 0.01: continue
        tw = c.tlen(txt, 38, True); px1 = DET[2] - 44; px0 = px1 - tw - 56
        fillc = mix(mix(bgc, WHITE, wgt), WHITE, a)
        c.rr(px0, y0 + 270 - 36, px1, y0 + 270 + 36, 36, fill=fillc)
        c.text(px0 + 28, y0 + 271, txt, 38, mix(mix(col, fillc, wgt), WHITE, a), bold=True, anchor="lm")
    c.line([(DET[0] + 4, y0 + 380), (DET[2] - 4, y0 + 380)], mix(LINE, WHITE, a), 3)
    ts, gap = 190, 18
    gx0 = (1000 - (4 * ts + 3 * gap)) / 2
    for idx in range(12):
        r_, c_ = divmod(idx, 4)
        x = gx0 + c_ * (ts + gap); y = y0 + 420 + r_ * (ts + gap)
        top, bot = TILE_COLS[idx]
        c.rr(x, y, x + ts, y + ts, 22, fill=mix(top, WHITE, a))
        c.poly([(x + 6, y + ts - 6), (x + ts * 0.38, y + ts * 0.5), (x + ts * 0.62, y + ts * 0.72), (x + ts * 0.78, y + ts * 0.58), (x + ts - 6, y + ts - 6)], mix(bot, WHITE, a))
        c.circ(x + ts * 0.7, y + ts * 0.28, ts * 0.1, fill=mix(WHITE, WHITE, a))
        if idx in KEEP: sel = 1.0
        else:
            j = DROP_ORDER.index(idx)
            sel = 1 - ease((k * 1.25 - j * 0.09) / 0.12)
        if sel < 1:   # 빠진 사진은 흐리게
            ov = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
            ImageDraw.Draw(ov).rounded_rectangle((c.p(x), c.p(y), c.p(x + ts), c.p(y + ts)), radius=c.p(22), fill=(255, 255, 255, int(170 * (1 - sel) * a)))
            c.img.alpha_composite(ov)
        cx, cy, rr_ = x + ts - 34, y + 34, 22
        c.circ(cx, cy, rr_, fill=mix(mix(ACCENT, WHITE, sel), WHITE, a), outline=mix(WHITE, WHITE, a), width=4)
        if sel > 0.5: check_mark(c, cx, cy, rr_, mix(INK, ACCENT, a))
    n = ease((k - 0.75) / 0.25)
    c.text(DET[0] + 52, y0 + 1080, "3 selected", 40, mix(TEAL_D, WHITE, a * n), bold=True, anchor="lm")

def draw_trk(c, st, a):
    det_head(c, "Tracking", a)
    y0 = DET[1]
    x0, x1 = DET[0], DET[2]
    c.text(x0 + 52, y0 + 236, "Allow Apps to", 44, mix(TXT, WHITE, a), bold=True, anchor="lm")
    c.text(x0 + 52, y0 + 296, "Request to Track", 44, mix(TXT, WHITE, a), bold=True, anchor="lm")
    k = st["trk"]
    tx1, ty = x1 - 50, y0 + 266
    tw_, th_ = 150, 86
    tx0 = tx1 - tw_
    c.rr(tx0, ty - th_ / 2, tx1, ty + th_ / 2, th_ / 2, fill=mix(mix(GRAYBAR, DARK, k), WHITE, a))
    kx = tx1 - th_ / 2 - (tw_ - th_) * ease(k)
    c.circ(kx, ty, th_ / 2 - 8, fill=mix(WHITE, WHITE, a))
    tap = st["tap"]
    if 0 < tap < 1:   # 손 대신 청록 탭 표시
        r_ = 30 + 70 * tap
        c.circ(kx, ty, r_, outline=mix(ACCENT, WHITE, a * (1 - tap)), width=8)
    c.line([(x0 + 4, y0 + 400), (x1 - 4, y0 + 400)], mix(LINE, WHITE, a), 3)
    apps = [("Snap Shop", (214, 76, 128), "bag"), ("Sky Cast", (70, 160, 220), "sun")]
    n = st["asked"]
    for i, (nm, col, kind) in enumerate(apps):
        y = y0 + 540 + i * 190
        app_line(c, y, nm, None, col, kind, a)
        for txt, tc, wgt in (("Allowed", AMB, 1 - n), ("Asked not to track", TEAL_D, n)):
            if wgt <= 0.01: continue
            c.text(x0 + 186, y + 38, txt, 36, mix(tc, WHITE, a * wgt), anchor="lm")
    m = ease((k - 0.5) / 0.5)
    c.text(x0 + 52, y0 + 980, "No more tracking requests", 40, mix(TEAL_D, WHITE, a * m), bold=True, anchor="lm")

def draw_done(c, st, a):
    y0 = DET[1]
    n = sum(st["fix"])
    cx, cy = 500, y0 + 440
    full = clamp01(n - 2)
    c.circ(cx, cy, 170, fill=mix(mix(ACCENT, SOFT, full), WHITE, a))
    icon_shield(c, cx, cy, 190, mix(mix(INK, GRAYBAR, full), WHITE, a))
    if full > 0.3: check_mark(c, cx, cy + 4, 70, mix(ACCENT, INK, full) if full < 1 else mix(ACCENT, WHITE, a))
    k = int(math.floor(n + 1e-6))
    c.text(500, y0 + 720, f"{k} of 3 checked", 60, mix(TXT, WHITE, a), bold=True, anchor="mm")
    # 진행 막대
    bx0, bx1, by = 170, 830, y0 + 830
    c.rr(bx0, by, bx1, by + 22, 11, fill=mix(LINE, WHITE, a))
    if n > 0.02: c.rr(bx0, by, bx0 + (bx1 - bx0) * n / 3, by + 22, 11, fill=mix(ACCENT, WHITE, a))

DETAIL_FN = {"done": draw_done, "loc": draw_loc, "pho": draw_pho, "trk": draw_trk}

ST0 = {"ui": 0.0, "shield": 0.0, "rows": (0.0, 0.0, 0.0), "fix": (0.0, 0.0, 0.0), "hl": (0.0, 0.0, 0.0),
       "det": (("done", 0.0),), "loc": 0.0, "pho": 0.0, "trk": 0.0, "tap": 0.0, "asked": 0.0}

_ui_cache = {}
def ui_canvas(st):
    def rnd(v):
        if isinstance(v, tuple): return tuple(rnd(x) for x in v)
        return round(v, 3) if isinstance(v, float) else v
    key = tuple((k, rnd(v)) for k, v in sorted(st.items()))
    if key in _ui_cache: return _ui_cache[key]
    c = Cv(1000, UNITS_H, bg=SCREEN_BG + (255,))
    draw_rows(c, st)
    dets = [(k, a * st["ui"]) for k, a in st["det"] if a > 0.005]
    if dets:
        det_card(c, max(a for _, a in dets))
        for k, a in dets: DETAIL_FN[k](c, st, a)
    im = c.img.convert("RGB")
    if len(_ui_cache) > 40: _ui_cache.clear()
    _ui_cache[key] = im
    return im

def composite_screen(area, r, ui, alpha):
    """UI 이미지를 휴대폰 화면 자리에 붙임(보이는 부분만 잘라 확대 — 항상 선명). 가장자리·컷아웃은 화면 마스크."""
    if alpha <= 0: return area
    CW, CH = area.size
    x0, y0, x1, y1 = r
    s = CW / (x1 - x0)
    sx0, sy0 = (SCR[0] - x0) * s, (SCR[1] - y0) * s
    sx1, sy1 = (SCR[2] - x0) * s, (SCR[3] - y0) * s
    vx0, vy0 = max(0, int(math.floor(sx0))), max(0, int(math.floor(sy0)))
    vx1, vy1 = min(CW, int(math.ceil(sx1))), min(CH, int(math.ceil(sy1)))
    if vx1 <= vx0 or vy1 <= vy0: return area
    fx = UW / (sx1 - sx0); fy = UH / (sy1 - sy0)
    box = (max(0.0, (vx0 - sx0) * fx), max(0.0, (vy0 - sy0) * fy),
           min(float(UW), (vx1 - sx0) * fx), min(float(UH), (vy1 - sy0) * fy))
    piece = ui.resize((vx1 - vx0, vy1 - vy0), Image.Resampling.LANCZOS, box=box)
    m = SCRMASK.resize((CW, CH), Image.Resampling.LANCZOS, box=(x0, y0, x1, y1)).crop((vx0, vy0, vx1, vy1))
    if alpha < 1: m = m.point(lambda v: int(v * alpha))
    area = area.convert("RGB")
    area.paste(piece, (vx0, vy0), m)
    return area

# ---------------- 연출 효과(FX) ----------------
_grid = {}
def _xy(w, h):
    if (w, h) not in _grid:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        _grid[(w, h)] = (xx, yy)
    return _grid[(w, h)]

def parallax(fr, r, t):
    """E23: 넓은 화면에서만. 휴대폰 깊이를 기준(0 이동)으로 책상·소품이 반대 방향으로 조금씩."""
    if DEPTH is None: return fr
    x0, y0, x1, y1 = r
    w = clamp01(((x1 - x0) - 950) / 200)
    a = PAR_AMP * w * math.sin(2 * math.pi * t / 7.0)
    if abs(a) < 0.3: return fr
    import cv2
    CW, CH = fr.size
    sx, sy = (x1 - x0) / CW, (y1 - y0) / CH
    xx, yy = _xy(CW, CH)
    dc = cv2.remap(DEPTH, (xx * sx + x0).astype(np.float32), (yy * sy + y0).astype(np.float32), cv2.INTER_LINEAR)
    dx = (dc - DMON) * a
    arr = np.asarray(fr.convert("RGB"))
    out = cv2.remap(arr, xx + dx, yy + 0.3 * dx, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(out)

def screen_pos(cam):
    x0, y0, x1, y1 = rect_of(cam); s = AREA_W / (x1 - x0)
    return np.array([((SCR[0] + SCR[2]) / 2 - x0) * s, ((SCR[1] + SCR[3]) / 2 - y0) * s])

def motion_blur(fr, v):
    """E20: 카메라가 빠르게 움직이는 프레임에 이동 방향 블러."""
    L = float(np.hypot(v[0], v[1]))
    if L < BLUR_MIN: return fr
    import cv2
    ux, uy = v / L
    L = min(L, 56.0) * 0.85
    n = int(min(11, max(4, L / 6)))
    arr = np.asarray(fr.convert("RGB")).astype(np.float32)
    acc = np.zeros_like(arr)
    for i in range(n):
        o = (i / (n - 1) - 0.5) * L
        Mt = np.float32([[1, 0, ux * o], [0, 1, uy * o]])
        acc += cv2.warpAffine(arr, Mt, (arr.shape[1], arr.shape[0]), borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(np.clip(acc / n, 0, 255).astype(np.uint8))

# ---------------- 그래픽 요소 ----------------
def font(path, size): return ImageFont.truetype(path, size)

def parse_marked(text):
    words, cur, run, acc = [], [], "", False
    for ch in text:
        if ch == "*":
            if run: cur.append((run, acc)); run = ""
            acc = not acc
        elif ch == " ":
            if run: cur.append((run, acc)); run = ""
            if cur: words.append(cur); cur = []
        else:
            run += ch
    if run: cur.append((run, acc))
    if cur: words.append(cur)
    return words

def word_w(wd, f): return sum(f.getlength(t) for t, _ in wd)
def line_w(ws, f): return sum(word_w(w, f) for w in ws) + f.getlength(" ") * (len(ws) - 1)

def layout_lines(text, f, maxw):
    lines, cur = [], []
    for wd in parse_marked(text):
        trial = cur + [wd]
        if cur and line_w(trial, f) > maxw:
            lines.append(cur); cur = [wd]
        else:
            cur = trial
    if cur: lines.append(cur)
    return lines

def caption_img(lines_text, size=P(42), maxw=P(620)):
    f = font(FONT_B, size)
    all_lines = []
    for t in lines_text:
        all_lines += layout_lines(t, f, maxw)
    lh = int(size * 1.28)
    padx, pady = P(26), P(16)
    tw = max(line_w(l, f) for l in all_lines)
    bw, bh = int(tw + padx * 2), lh * len(all_lines) + pady * 2
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(18), fill=(10, 12, 14, 185))
    sp = f.getlength(" ")
    for li, l in enumerate(all_lines):
        x = (bw - line_w(l, f)) / 2
        y = pady + li * lh + (lh - size) / 2 - size * 0.12
        for wd in l:
            for t, acc in wd:
                d.text((x, y), t, font=f, fill=ACCENT + (255,) if acc else (255, 255, 255, 255))
                x += f.getlength(t)
            x += sp
    return im

def badge_img(n, word="STEP"):
    f = font(FONT_XB, P(30)); txt = f"{word} {n}"; tw = f.getlength(txt)
    f2 = font(FONT_B, P(26)); t2 = " / 3"; tw2 = f2.getlength(t2)
    bw, bh = int(tw + tw2 + P(40)), P(54)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(27), fill=ACCENT + (255,))
    d.text((P(20), P(9)), txt, font=f, fill=(12, 20, 22, 255))
    d.text((P(20) + tw, P(13)), t2, font=f2, fill=(12, 20, 22, 200))
    return im

def paste_alpha(dst, src, xy, alpha):
    if alpha <= 0: return
    if alpha < 1:
        src = src.copy()
        src.putalpha(src.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(src, (int(round(xy[0])), int(round(xy[1]))))

# ---------------- 고정 바 ----------------
def make_bars():
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(frame)
    lines = [l.strip() for l in TITLE.split("|")]
    size = 66
    while size > 40 and max(font(FONT_XB, P(size)).getlength(l) for l in lines) > P(640): size -= 1
    f = font(FONT_XB, P(size))
    lh = int(P(size) * 1.18)
    y = (TOP - lh * len(lines)) / 2 + P(6)
    for l in lines:
        d.text(((W - f.getlength(l)) / 2, y), l, font=f, fill=(255, 255, 255, 255)); y += lh
    bh = H - (TOP + AREA_H)
    lp = os.path.join(HERE, "LUMIVANI_background.png")
    if os.path.exists(lp):
        logo = Image.open(lp).convert("RGB")
        lw, lh2 = logo.size
        ch = lw * bh / W
        cy = lh2 * 0.517
        crop = logo.crop((0, int(cy - ch / 2), lw, int(cy + ch / 2))).resize((W, bh), Image.Resampling.LANCZOS)
        frame.paste(crop, (0, TOP + AREA_H))
    else:
        print("⚠ LUMIVANI_background.png 없음 — 임시 로고 바로 만듭니다(검토용)")
        fl = font(FONT_XB, P(40)); t = "LUMIVANI"
        d.text(((W - fl.getlength(t)) / 2, TOP + AREA_H + bh / 2 - P(26)), t, font=fl, fill=ACCENT + (255,))
    return frame

# ---------------- 요약 카드 ----------------
SUM_ROWS = ["Location: While Using the App", "Photos: only the ones they need", "Tracking requests: off"]
SUM_T1, SUM_T2 = "3 iPhone privacy settings", "to check today"
PAPER = (247, 244, 236)

def sum_thumbs(size):
    """요약 카드 썸네일 3개 — 작은 크기에서도 읽히게 따로 그림(184x138 단위)."""
    k = size[0] / 184
    out = []
    c = Cv(184, 138, k, WHITE + (255,))            # 1 위치: 핀 + 선택 점
    c.circ(36, 69, 26, fill=ICON_BG[0]); icon_pin(c, 36, 69, 34, ICON_FG[0])
    for i, y in enumerate((40, 69, 98)):
        on = i == 1
        c.circ(84, y, 9, fill=TEAL_D if on else WHITE, outline=None if on else GRAYBAR, width=2.2)
        if on: c.circ(84, y, 3.5, fill=WHITE)
        c.rr(100, y - 4, 100 + (50, 70, 44)[i], y + 4, 3, fill=TEAL_D if on else GRAYBAR)
    out.append(c.img.convert("RGB"))
    c = Cv(184, 138, k, WHITE + (255,))            # 2 사진: 3장만 체크
    for idx in range(8):
        r_, c_ = divmod(idx, 4)
        x, y = 16 + c_ * 40, 26 + r_ * 46
        top, bot = TILE_COLS[idx]
        keep = idx in (0, 5, 7)
        c.rr(x, y, x + 36, y + 40, 5, fill=top if keep else (236, 238, 240))
        c.circ(x + 28, y + 9, 6, fill=ACCENT if keep else WHITE, outline=None if keep else GRAYBAR, width=1.4)
    out.append(c.img.convert("RGB"))
    c = Cv(184, 138, k, WHITE + (255,))            # 3 추적: 꺼진 스위치
    c.rr(52, 49, 132, 89, 20, fill=GRAYBAR)
    c.circ(72, 69, 16, fill=WHITE)
    out.append(c.img.convert("RGB"))
    return [t.resize(size, Image.Resampling.LANCZOS) if t.size != size else t for t in out]

def _wrap(txt, fr, maxw):
    lines, cur = [], ""
    for w in txt.split(" "):
        t = (cur + " " + w).strip()
        if fr.getlength(t) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    return lines

def card_title(d):
    sz = 44
    while sz > 30 and font(FONT_XB, P(sz)).getlength(SUM_T1) > AREA_W - P(60): sz -= 1
    ft = font(FONT_XB, P(sz))
    d.text(((AREA_W - ft.getlength(SUM_T1)) / 2, P(54)), SUM_T1, font=ft, fill=(255, 255, 255, 255))
    d.text(((AREA_W - ft.getlength(SUM_T2)) / 2, P(106)), SUM_T2, font=ft, fill=ACCENT + (255,))

def make_card(bg_src):
    """기준본: 반투명 줄 카드."""
    bg = bg_src.filter(ImageFilter.GaussianBlur(P(14)))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (8, 10, 12)), 0.72).convert("RGBA")
    card_title(ImageDraw.Draw(bg))
    rows = []
    fr = font(FONT_B, P(32))
    for i, (txt, th) in enumerate(zip(SUM_ROWS, sum_thumbs((P(184), P(138))))):
        row = Image.new("RGBA", (P(660), P(168)), (0, 0, 0, 0))
        rd = ImageDraw.Draw(row)
        rd.rounded_rectangle((0, 0, P(660) - 1, P(168) - 1), radius=P(22), fill=(255, 255, 255, 22))
        m = Image.new("L", th.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, th.size[0] - 1, th.size[1] - 1), P(16), fill=255)
        row.paste(th, (P(15), P(15)), m)
        rd.ellipse((P(216), P(64), P(256), P(104)), fill=ACCENT + (255,))
        num = f"{i + 1}"; fnum = font(FONT_XB, P(30))
        rd.text((P(236) - fnum.getlength(num) / 2, P(64)), num, font=fnum, fill=(12, 20, 22, 255))
        lines = _wrap(txt, fr, P(290))
        yy = P(84 - len(lines) * 21 - 4)
        for l in lines:
            rd.text((P(272), yy), l, font=fr, fill=(255, 255, 255, 255)); yy += P(42)
        rows.append(row)
    return bg, rows

ROT = (-1.4, 0.9, -0.7)
def make_card_paper(bg_src):
    """시험본 E24: 종이 카드 + 테이프."""
    bg = bg_src.filter(ImageFilter.GaussianBlur(P(14)))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (8, 10, 12)), 0.72).convert("RGBA")
    card_title(ImageDraw.Draw(bg))
    rows = []
    fr = font(FONT_B, P(32))
    for i, (txt, th) in enumerate(zip(SUM_ROWS, sum_thumbs((P(176), P(132))))):
        pw, ph = P(660), P(168)
        row = Image.new("RGBA", (pw + P(40), ph + P(40)), (0, 0, 0, 0))
        rd = ImageDraw.Draw(row)
        ox, oy = P(20), P(20)
        sh = Image.new("RGBA", row.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((ox + P(4), oy + P(8), ox + pw + P(4), oy + ph + P(8)), radius=P(10), fill=(0, 0, 0, 120))
        row.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(8))))
        rd.rounded_rectangle((ox, oy, ox + pw, oy + ph), radius=P(10), fill=PAPER + (255,))
        m = Image.new("L", th.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, th.size[0] - 1, th.size[1] - 1), P(10), fill=255)
        row.paste(th, (ox + P(18), oy + P(18)), m)
        ImageDraw.Draw(row).rounded_rectangle((ox + P(18), oy + P(18), ox + P(18) + th.size[0], oy + P(18) + th.size[1]),
                                              radius=P(10), outline=(214, 208, 196, 255), width=P(2))
        rd.ellipse((ox + P(214), oy + P(64), ox + P(254), oy + P(104)), fill=ACCENT + (255,))
        num = f"{i + 1}"; fnum = font(FONT_XB, P(30))
        rd.text((ox + P(234) - fnum.getlength(num) / 2, oy + P(64)), num, font=fnum, fill=(12, 20, 22, 255))
        lines = _wrap(txt, fr, P(290))
        yy = oy + P(84 - len(lines) * 21 - 4)
        for l in lines:
            rd.text((ox + P(270), yy), l, font=fr, fill=TXT + (255,)); yy += P(42)
        tape = Image.new("RGBA", (P(120), P(34)), (232, 222, 190, 190))
        tape = tape.rotate(-4 + 3 * i, expand=True, resample=Image.Resampling.BICUBIC)
        row.alpha_composite(tape, (ox + pw // 2 - tape.size[0] // 2, oy - P(14)))
        rows.append(row.rotate(ROT[i], expand=False, resample=Image.Resampling.BICUBIC))
    return bg, rows

def check_img(size=P(58)):
    s = size * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=ACCENT + (255,))
    d.line([(s * 0.27, s * 0.52), (s * 0.44, s * 0.68), (s * 0.74, s * 0.34)], fill=(12, 20, 22, 255), width=int(s * 0.11), joint="curve")
    return im.resize((size, size), Image.Resampling.LANCZOS)

def stamp_img(size=P(74)):
    s = size * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((s * 0.04, s * 0.04, s * 0.96, s * 0.96), outline=ACCENT + (255,), width=int(s * 0.08))
    d.ellipse((s * 0.17, s * 0.17, s * 0.83, s * 0.83), fill=ACCENT + (235,))
    d.line([(s * 0.32, s * 0.52), (s * 0.45, s * 0.65), (s * 0.70, s * 0.37)], fill=(12, 20, 22, 255), width=int(s * 0.09), joint="curve")
    return im.rotate(-12, resample=Image.Resampling.BICUBIC).resize((size, size), Image.Resampling.LANCZOS)

def find_bgm():
    c = sorted(glob.glob(os.path.join(HERE, "*bgm.mp3")))
    if c: return c[0]
    others = sorted(glob.glob(os.path.join(HERE, "*.mp3")))
    pref = [p for p in others if any(k in os.path.basename(p).lower() for k in ("bgm", "driving", "mixkit"))]
    pick = pref[0] if pref else (others[0] if len(others) == 1 else None)
    if pick: print(f"※ 이름이 bgm.mp3로 끝나는 파일이 없어 '{os.path.basename(pick)}' 을 배경음으로 씁니다")
    return pick

# ---------------- 렌더 ----------------
def main():
    clips = load_clips() if (os.environ.get("PREVIEW") or AUDIO_ONLY) else None
    if clips is None: clips = tts_all()
    segs, lines, total = build_timeline(clips)
    print(f"total {total:.2f}s (TTS={TTS}, FX={FX})")
    bars = make_bars()
    chk, stamp = check_img(), stamp_img()
    badges = {s: badge_img(n) for n, s in [(1, "s1"), (2, "s2"), (3, "s3")]}
    cap_cache = {}

    def L(seg, i): return segs[seg]["lines"][i]
    def l1(seg): return L(seg, 0)["start"]
    def l2(seg): return L(seg, 1)["start"]
    def l2e(seg): return L(seg, 1)["start"] + L(seg, 1)["dur"]
    STEP_I = {"s1": 0, "s2": 1, "s3": 2}

    # ---- 카메라 키프레임 (시각, 위치, 움직임 방식) ----
    if FX:
        K = [(0.0, HOOK0, "lin"), (0.55, ROWS_A, "out"), (l2("hook") - 0.25, ROWS_B, "lin"),
             (l2("hook") + 0.30, SCR_FULL_A, "fast"), (segs["hook"]["end"], SCR_FULL_B, "lin")]
        for s in ("s1", "s2", "s3"):
            i = STEP_I[s]; t0, t1 = segs[s]["start"], segs[s]["end"]
            # 구간이 바뀔 때(STEP n → n+1)만 빠른 휩. 같은 STEP 안에서 아래 세부 화면으로 내려가거나
            # 화면 전체로 물러날 때는 천천히(1.1초·0.75초) — 빠르게 확 내려가면 어지럽다는 피드백(2026-10-14)
            m = l2(s) - 0.60; ce = l2e(s) - 0.20
            K += [(t0 + 0.32, ROW_A(i), "whip"), (m, ROW_B(i), "lin"), (m + SLOW_DOWN, DET_A, "fast"),
                  (ce, DET_B, "lin"), (ce + SLOW_OUT, SCR_FULL_A, "fast"), (t1, SCR_FULL_B, "lin")]
        K += [(segs["end"]["start"], END_A, "fast"), (segs["cta"]["end"], END_B, "lin")]
    else:
        K = [(0.0, FULL, "lin"), (0.9, FULL_PUSH, "lin"), (1.9, ROWS_A, "fast"), (segs["hook"]["end"], ROWS_B, "lin")]
        for s in ("s1", "s2", "s3"):
            t0, t1 = segs[s]["start"], segs[s]["end"]
            m = l2(s) - 0.35
            K += [(t0 + 1.1, ROWS_A, "fast"), (m, ROWS_B, "lin"), (m + 1.0, DET_A, "fast"), (t1, DET_B, "lin")]
        K += [(segs["end"]["start"] + 0.6, END_A, "fast"), (segs["cta"]["end"], END_B, "lin")]

    def cam_at(t):
        if t <= K[0][0]: return K[0][1]
        for (ta, ca, _), (tb, cb, mode) in zip(K, K[1:]):
            if ta <= t < tb:
                return lerp_cam(ca, cb, EASES[mode]((t - ta) / max(1e-6, tb - ta)))
        return K[-1][1]

    def state_at(t):
        st = dict(ST0)
        seg = next((s for s in ORDER if segs[s]["start"] <= t < segs[s]["end"]), "cta")
        st["ui"] = 1.0
        if seg == "hook":      # 결과 먼저: 3줄이 주황 → 청록 체크
            if FX: r0, f0, df = 0.20, 0.85, 0.30
            else:  r0, f0, df = 0.90, 1.75, 0.30
            st["rows"] = tuple(ease((t - (r0 + 0.10 * i)) / 0.2) for i in range(3))
            st["fix"] = tuple(ease((t - (f0 + df * i)) / 0.25) for i in range(3))
            st["shield"] = ease((t - (f0 + df * 2 + 0.1)) / 0.3)
            st["det"] = ()     # 훅은 설정 3줄만(아래 세부 화면 없음)
            return st
        st["rows"] = (1.0, 1.0, 1.0)
        # 단계별 해결 시점
        fix_t = {"s1": l2("s1") + 0.95, "s2": l2("s2") + 1.45, "s3": l2("s3") + 0.95}
        st["fix"] = tuple(ease((t - fix_t[s]) / 0.3) for s in ("s1", "s2", "s3"))
        st["loc"] = ease((t - (l2("s1") + 0.35)) / 0.6)
        st["pho"] = clamp01((t - (l2("s2") + 0.30)) / 1.15)
        st["tap"] = clamp01((t - (l2("s3") + 0.25)) / 0.35)
        st["trk"] = ease((t - (l2("s3") + 0.45)) / 0.3)
        st["asked"] = ease((t - (l2("s3") + 0.85)) / 0.3)
        if seg in ("s1", "s2", "s3"):
            i = STEP_I[seg]; t0, t1 = segs[seg]["start"], segs[seg]["end"]
            st["hl"] = tuple((ease((t - (t0 + 0.2)) / 0.3) * (1 - ease((t - (t1 - 0.35)) / 0.3))) if j == i else 0.0 for j in range(3))
            key = {"s1": "loc", "s2": "pho", "s3": "trk"}[seg]
            prev = {"s1": None, "s2": "loc", "s3": "pho"}[seg]
            a_in = ease((t - (l2(seg) - 0.60)) / 0.50)   # 세부 화면은 둘째 문장(카메라가 내려갈 때) 나타남
            dets = [(key, a_in)]
            if prev: dets.insert(0, (prev, 1 - ease((t - t0) / 0.3)))
            st["det"] = tuple(dets)
        elif seg == "sum":
            st["det"] = (("trk", 1.0),)
        else:   # end, cta: 다 됐음
            st["fix"] = (1.0, 1.0, 1.0)
            e0 = segs["end"]["start"]
            st["shield"] = ease((t - (e0 + 0.3)) / 0.4)
            st["det"] = (("trk", 1 - ease((t - e0) / 0.3)), ("done", ease((t - (e0 + 0.15)) / 0.35)))
        return st

    def ui_for(seg, t):
        if seg == "s1":       # 훅의 '결과' 화면에서 단계 화면으로 — 카메라가 움직이는 동안 겹쳐서 바뀜
            k = ease((t - (segs["s1"]["start"] + 0.10)) / 0.40)
            if k < 1: return Image.blend(ui_canvas(state_at(segs["hook"]["end"] - 1e-3)), ui_canvas(state_at(t)), k)
        return ui_canvas(state_at(t))

    def scene(seg, t, blur=True):
        cam = cam_at(t)
        r = rect_of(cam)
        if seg == "hook":
            k_on = ease(t / 0.25) if FX else ease((t - 0.35) / 0.5)
            fr = blend(view_r("base", r), view_r("on", r), k_on)
            fr = composite_screen(fr, r, ui_for(seg, t), k_on)
        else:
            fr = composite_screen(view_r("on", r), r, ui_for(seg, t), 1.0)
        if FX:
            fr = parallax(fr, r, t)
            if blur and t >= 1.0 / FPS:
                fr = motion_blur(fr, screen_pos(cam) - screen_pos(cam_at(t - 1.0 / FPS)))
        return fr.convert("RGBA")

    s3_last = scene("s3", segs["s3"]["end"] - 1e-3, blur=False)
    card_bg, card_rows = (make_card_paper if FX else make_card)(s3_last.convert("RGB"))

    def caption_for(t):
        out = []
        for seg in ORDER:
            Sg = segs[seg]
            if not (Sg["start"] <= t < Sg["end"]) or seg == "sum": continue
            LL = Sg["lines"]
            for j, l in enumerate(LL):
                st = max(l["start"] - 0.08, Sg["start"])
                en = LL[j + 1]["start"] - 0.08 if j + 1 < len(LL) else Sg["end"]
                if st <= t < en:
                    a = min(ease((t - st) / 0.15), 1 - ease((t - (en - 0.15)) / 0.15) if j + 1 < len(LL) else (1.0 if seg == "cta" else 1 - ease((t - (en - 0.22)) / 0.2)))
                    out.append(((l["cap"],), a, seg))
        return out

    def sum_frame(t):
        Sg = segs["sum"]
        if FX:     # E21 청록 와이프 → E24 종이 카드 + 도장
            p = (t - Sg["start"]) / 0.56
            area = (s3_last if p < 0.5 else card_bg).copy()
            if p >= 0.5:
                for i, row in enumerate(card_rows):
                    on = ease((t - (Sg["lines"][i]["start"] - 0.05)) / 0.25)
                    y = P(196 + i * 186) - P(20)
                    paste_alpha(area, row, (P(30) - P(20), y), 0.55 + 0.45 * on)
                    if on > 0:
                        kk = clamp01((t - (Sg["lines"][i]["start"] - 0.05)) / 0.18)
                        sc = 1.55 - 0.55 * ease(kk)
                        cs = stamp.resize((max(2, int(stamp.size[0] * sc)), max(2, int(stamp.size[1] * sc))), Image.Resampling.LANCZOS)
                        paste_alpha(area, cs, (P(30 + 660 - 52) - cs.size[0] / 2, y + P(20) + P(84) - cs.size[1] / 2), ease(kk * 1.6))
            if p < 1:
                q = ease(p * 2) if p < 0.5 else ease((p - 0.5) * 2)
                ov = Image.new("RGBA", area.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
                sk = P(90)
                fx_ = -sk + (AREA_W + 2 * sk) * q
                if p < 0.5: d.polygon([(0, 0), (fx_ + sk, 0), (fx_, AREA_H), (0, AREA_H)], fill=ACCENT + (255,))
                else:       d.polygon([(fx_ + sk, 0), (AREA_W, 0), (AREA_W, AREA_H), (fx_, AREA_H)], fill=ACCENT + (255,))
                area.alpha_composite(ov)
            return area
        k = ease((t - Sg["start"]) / 0.5)
        area = Image.blend(s3_last, card_bg, k) if k < 1 else card_bg.copy()
        for i, row in enumerate(card_rows):
            on = ease((t - (Sg["lines"][i]["start"] - 0.05)) / 0.25)
            y = P(196 + i * 186)
            paste_alpha(area, row, (P(30), y), (0.5 + 0.5 * on) * k)
            if on > 0:
                sc = 0.6 + 0.4 * min(1, on * 1.15) + (0.08 * math.sin(min(1, on) * math.pi))
                cs = chk.resize((max(2, int(P(58) * sc)), max(2, int(P(58) * sc))), Image.Resampling.LANCZOS)
                paste_alpha(area, cs, (P(30 + 660 - 40 - 10) - cs.size[0] / 2, y + P(84) - cs.size[1] / 2), on * k)
        return area

    def render(t):
        seg = next((s for s in ORDER if segs[s]["start"] <= t < segs[s]["end"]), "cta")
        if seg == "sum":
            area = sum_frame(t)
        else:
            area = scene(seg, t)
            if seg in ("end", "cta"):
                ck = ease((t - segs["end"]["start"]) / 0.5)
                if ck < 1:
                    if "card_end" not in cap_cache: cap_cache["card_end"] = sum_frame(segs["sum"]["end"] - 1e-3)
                    area = Image.blend(cap_cache["card_end"], area, ck)
        for s in ("s1", "s2", "s3"):
            Sg = segs[s]
            if seg != "sum" and Sg["start"] <= t < Sg["end"] + 0.3:
                a = ease((t - Sg["start"]) / 0.3) * (1 - ease((t - Sg["end"]) / 0.3))
                paste_alpha(area, badges[s], (P(26), P(22)), a)
        for texts, a, sg in caption_for(t):
            if texts not in cap_cache: cap_cache[texts] = caption_img(list(texts))
            ci = cap_cache[texts]
            paste_alpha(area, ci, ((AREA_W - ci.size[0]) / 2, AREA_H - P(40) - ci.size[1]), a)
        frame = bars.copy()
        frame.paste(area.convert("RGB"), (0, TOP))
        return frame.convert("RGB")

    if os.environ.get("PREVIEW"):
        pdir = os.path.join(HERE, "preview_fx" if FX else "preview")
        os.makedirs(pdir, exist_ok=True)
        for ts in os.environ["PREVIEW"].split(","):
            render(float(ts)).save(os.path.join(pdir, f"t{float(ts):05.2f}.png"))
        json.dump({k: {"start": v["start"], "end": v["end"], "lines": [l["start"] for l in v["lines"]],
                       "durs": [l["dur"] for l in v["lines"]]} for k, v in segs.items()},
                  open(os.path.join(pdir, "segs.json"), "w"), indent=1)
        print("preview saved"); return
    if AUDIO_ONLY and os.path.exists(RAW):
        print("소리만 다시 섞습니다 — 영상은 그대로 씁니다")
    else:
        n_frames = int(math.ceil(total * FPS))
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                               "-b:v", "10M", "-maxrate", "14M", "-bufsize", "20M",
                               "-pix_fmt", "yuv420p", "-profile:v", "high", RAW], stdin=subprocess.PIPE)
        import time
        t_start = time.time()
        for fi in range(n_frames):
            ff.stdin.write(render(fi / FPS).tobytes())
            if fi % 60 == 0 or fi == n_frames - 1:
                el = time.time() - t_start
                left = el / (fi + 1) * (n_frames - fi - 1)
                print(f"  렌더 {fi + 1}/{n_frames} 프레임 ({(fi + 1) / n_frames * 100:.0f}%) — 남은 시간 약 {left / 60:.1f}분", flush=True)
        ff.stdin.close(); ff.wait()

    # ---------------- 오디오 ----------------
    import soundfile as sf
    sr = 24000
    narr = np.zeros(int((total + 0.5) * sr), dtype=np.float32)
    speech = []
    for l in lines:
        s, _ = clips[(l["seg"], l["i"])]
        i0 = int(l["start"] * sr)
        narr[i0:i0 + len(s)] += s
        speech.append(s)
    peak = np.max(np.abs(narr)); narr *= 0.89 / peak
    sf.write(NARR_WAV, narr, sr)
    sp = np.concatenate(speech) * (0.89 / peak)
    narr_db = 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    bgm = find_bgm()
    gain = None
    if bgm:
        tmp = os.path.join(HERE, "bgm_probe.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(BGM_START), "-i", bgm, "-t", str(total), "-ac", "1", "-ar", str(sr), tmp], check=True)
        b, _ = sf.read(tmp)
        bgm_db = 20 * math.log10(np.sqrt(np.mean(b ** 2)) + 1e-9)
        gain = (narr_db - BGM_BELOW_DB) - bgm_db
        print(f"narr {narr_db:.1f} dBFS, bgm {bgm_db:.1f} dBFS, gain {gain:+.1f} dB")
        fo = total - 1.5
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", RAW, "-i", NARR_WAV,
                        "-ss", str(BGM_START), "-i", bgm, "-filter_complex",
                        f"[1:a]aresample=48000,apad[n];[2:a]aresample=48000,atrim=0:{total:.3f},volume={gain:.2f}dB,"
                        f"afade=t=in:st=0:d=0.3,afade=t=out:st={fo:.3f}:d=1.5[b];"
                        f"[n][b]amix=inputs=2:normalize=0:duration=shortest,atrim=0:{total:.3f}[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", OUT], check=True)
    else:
        print("⚠ 배경음 mp3 없음 — 나레이션만 넣습니다(검토용)")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", RAW, "-i", NARR_WAV,
                        "-filter_complex", f"[1:a]aresample=48000,apad,atrim=0:{total:.3f}[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", OUT], check=True)
    json.dump({"total": total, "segments": {k: {"start": v["start"], "end": v["end"]} for k, v in segs.items()},
               "lines": [{k: l[k] for k in ("seg", "start", "dur", "txt")} for l in lines], "bgm_gain_db": gain},
              open(os.path.join(HERE, "timeline_fx.json" if FX else "timeline.json"), "w"), indent=1, ensure_ascii=False)
    print("done", OUT)
    if not bgm:
        print("=" * 64)
        print("배경음 파일을 찾지 못해 나레이션만 들어간 영상입니다 — 최종본으로 쓰지 마세요.")
        print("이 폴더에 BGM mp3(mixkit-driving-ambition-32_bgm.mp3)를 넣은 뒤")
        print(f"    python {os.path.basename(__file__)} audio")
        print("를 실행하면 영상은 다시 만들지 않고 소리만 몇 초 만에 다시 섞습니다.")
        print("=" * 64)
    else:
        print(f"배경음: {os.path.basename(bgm)}")

if __name__ == "__main__":
    main()

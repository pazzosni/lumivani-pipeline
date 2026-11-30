# -*- coding: utf-8 -*-
"""
build_1015.py — LUMIVANI 숏폼 1015-01 「작은 집을 위한 숨은 수납 아이디어 3가지」 조립 스크립트
(build_1014 기반 — 레이아웃·자막·배지·요약 카드·오디오 규칙 동일)

연출: 설명서형(STEP 1·2·3) — 실사 작은 침실 한 장면 고정(같은 구도의 사진 4장, 누적 편집)
  - base(어수선) → step1(침대 아래 상자) → step2(문 뒤 정리함) → step3(수납 오토만)
  - 훅: 어수선한 방 → 0.9~1.6초 깨끗해진 방(결과 먼저)
  - 구간마다 설명 부위로 카메라 확대 이동 + 청록 테두리(바깥 살짝 어둡게) → 둘째 문장에서 이동 중 디졸브
  - 요약 카드 → 엔딩(어수선 → 깨끗) → 저장 유도
  - 화면 글자는 하단 자막 + 왼쪽 위 STEP 배지만
  - 상단 제목: 궁금증 문장 + *별표* 부분 노란 강조(2026-10-15 규칙, title_accent_snippet.py)

FX = True 이면 연출 강화 시험본(결과 1015-01_final_test.mp4):
  E19 0초부터 움직이는 훅 / E16 문장마다 구도 변화 / E20 STEP 전환 휩 + 모션 블러(같은 STEP 안은 천천히)
  E21 청록 와이프 / E24 종이 카드 + 도장 / E23 깊이 패럴랙스(넓은 화면에서만)

이미지 정리(자동): 사진 바깥 흰 테두리 잘라냄 → 2048로 맞춤 / 신발 상자 로고·라벨, 모자 로고 메움(base·step1)
                 / 오른쪽 아래 ✦ 표시 지움(큰 ✦가 슬리퍼에 걸린 step1은 base의 같은 자리로 덮음)

레이아웃: 1080x1920 / 상단 바 0~450 영어 제목 / 영상 영역 450~1608 (1080x1158) / 하단 바 로고 이미지
오디오: 나레이션 Kokoro af_heart(문장 사이 0.65초 쉼) + BGM 일정 음량(덕킹 없음, 나레이션보다 12dB 낮게), 끝 1.5초 페이드아웃
사용법: python build_1015.py   (같은 폴더에 1015-01_base/step1/step2/step3.png, *bgm.mp3, LUMIVANI_background.png
        Inter 폰트는 영상작업\\fonts 또는 같은 폴더, kokoro 모델은 ../kokoro 폴더)
        시험본은 python build_1015_fx.py (깊이 모델 depth_anything_v2_vits.onnx — 같은 폴더 또는 ../models, pip install onnxruntime)
미리보기: PREVIEW="1.0,6.3" python build_1015.py → preview 폴더에 그 시점 프레임만 저장
소리만 다시: python build_1015.py audio → 영상은 그대로 두고 나레이션+BGM만 다시 섞음(몇 초)
※ 로고·BGM 파일이 없으면 검토용으로 임시 로고 바·BGM 없이 만듦(경고 출력)
"""
import os, sys, glob, math, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FX = True                        # 연출 강화 시험본 (build_1015.py와 이 한 줄만 다름)

HERE = os.path.dirname(os.path.abspath(__file__))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(errors="replace")
    except Exception: pass
AUDIO_ONLY = len(sys.argv) > 1 and sys.argv[1].lower() == "audio"
EP = "1015-01"
OUT = os.path.join(HERE, f"{EP}_final_test.mp4" if FX else f"{EP}_final.mp4")
RAW = os.path.join(HERE, "video_noaudio_fx.mp4" if FX else "video_noaudio.mp4")
NARR_WAV = os.path.join(HERE, "narration_fx.wav" if FX else "narration.wav")
W, H = 1080, 1920
S = W / 720
def P(v): return int(round(v * S))
TOP, AREA_H = P(300), P(772)
AREA_W = W
FPS = 30
TITLE = "YOUR SMALL ROOM HAS|3 *HIDDEN STORAGE* SPOTS"   # *별표* = 노란 강조
ACCENT = (64, 205, 190)
TITLE_ACCENT = (255, 214, 0)          # 상단 제목 강조(노랑) — 자막·배지 청록과 역할 구분

def _find_font(name):
    """Inter 폰트 찾기 — 이 폴더 → 영상작업\\fonts → 영상작업 → 윈도우 설치 폰트 → 다른 편 폴더(3·4번 등) 순서."""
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
HOOK_STACK = False
BGM_BELOW_DB = 12.0
BGM_START = 0.0                  # Mixkit 「Driving Ambition」 — 곡 처음부터

# ---- 연출 강화 설정(FX일 때만) ----
PAR_AMP = 26.0       # E23 입체 이동 세기
BLUR_MIN = 7.0       # E20 모션 블러가 켜지는 최소 속도(px/프레임)
SLOW_DOWN = 1.40     # 같은 STEP 안에서 둘째 구도로 옮기는 시간(초) — 빠른 휩은 STEP 전환에만(2026-10-14 피드백)
SLOW_OUT = 0.75      # 구간 끝 넓은 화면으로 물러나는 시간(초)

# ---------------- 이미지 (흰 테두리를 잘라 2048로 맞춘 좌표, 2026-10-15 실측) ----------------
SRC = 2048
KEYS = ("base", "step1", "step2", "step3")
CROP_DEFAULT = (56, 56, 1991, 1991)   # Flow 2K 원본의 사진 안쪽(흰 테두리 제외)
STAR_S = (1980, 1980, 30)             # 작은 ✦ (중심 x, y, 반지름) — 4장 모두
STAR_B = (1892, 1892, 58)             # 큰 ✦ — step1(슬리퍼 위)·step3(바닥)
LOGO_BOXES = {                        # AI가 넣은 로고·라벨 → 메움
    "base":  [(1088, 1731, 1144, 1787), (1900, 1412, 1944, 1452)],
    "step1": [(1900, 1412, 1944, 1452)],
}
# 설명 부위(테두리) — 원본 좌표
HL = {"s1": (12, 1592, 962, 1846), "s2": (1328, 346, 1852, 1582), "s3": (928, 958, 1384, 1662)}

def _detect_crop(arr):
    """흰 테두리 안쪽 찾기(실패하면 기본값)."""
    g = arr.astype(np.float32).mean(2); h, w = g.shape
    rows = [y for y in range(h) if g[y].std() < 6 and g[y].mean() > 225]
    cols = [x for x in range(w) if g[:, x].std() < 6 and g[:, x].mean() > 225]
    t = max([y for y in rows if y < h // 3], default=-1) + 1; b = min([y for y in rows if y > 2 * h // 3], default=h)
    l = max([x for x in cols if x < w // 3], default=-1) + 1; r = min([x for x in cols if x > 2 * w // 3], default=w)
    if not (20 < t < 120 and 20 < l < 120 and w - 120 < r < w - 20 and h - 120 < b < h - 20):
        return None
    return (l, t, r, b)

def _clone_patch(img, cx, cy, r, dx, dy=0):
    """(cx,cy) 원을 (dx,dy)만큼 떨어진 곳의 결로 덮음 — 가장자리는 부드럽게, 밝기는 주변에 맞춤."""
    R = r + 14
    y0, y1, x0, x1 = cy - R, cy + R, cx - R, cx + R
    y1c, x1c = min(y1, SRC), min(x1, SRC)
    ys, xs = np.mgrid[y0:y1c, x0:x1c]
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    a = np.clip((r + 12 - d) / 12, 0, 1)[..., None]
    dst = img[y0:y1c, x0:x1c].astype(np.float32)
    src = img[y0 + dy:y1c + dy, x0 + dx:x1c + dx].astype(np.float32)
    ring = (d > r + 2) & (d < r + 12)
    src = src + (dst[ring].mean(axis=0) - src[ring].mean(axis=0))
    img[y0:y1c, x0:x1c] = np.clip(src * a + dst * (1 - a), 0, 255).astype(np.uint8)
    return img

def _patch_from(img, other, cx, cy, r):
    """같은 자리의 다른 이미지(정리된 쪽)로 원을 덮음."""
    R = r + 14
    y0, y1, x0, x1 = cy - R, min(cy + R, SRC), cx - R, min(cx + R, SRC)
    ys, xs = np.mgrid[y0:y1, x0:x1]
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    a = np.clip((r + 12 - d) / 12, 0, 1)[..., None]
    src = other[y0:y1, x0:x1].astype(np.float32); dst = img[y0:y1, x0:x1].astype(np.float32)
    ring = (d > r + 2) & (d < r + 12)
    same = ring & (np.abs(dst - src).mean(axis=2) < 25)             # 두 이미지가 같은 내용(바닥)인 고리만으로
    if same.sum() > 20: src = src + (dst[same].mean(axis=0) - src[same].mean(axis=0))   # 밝기를 주변에 맞춤
    img[y0:y1, x0:x1] = np.clip(src * a + dst * (1 - a), 0, 255).astype(np.uint8)
    return img

def _inpaint_box(img, box, rad=9):
    import cv2
    m = np.zeros(img.shape[:2], np.uint8)
    x0, y0, x1, y1 = box
    m[y0:y1, x0:x1] = 255
    return cv2.inpaint(img, m, rad, cv2.INPAINT_TELEA)

LABEL_BOX = (998, 1888, 1131, 1945)  # base 신발 상자 앞면 바코드 라벨 — 바로 위 판지 결을 늘려 덮음

def _cover_label(img, box, feather=7):
    """라벨 자리를 바로 위 판지 결을 늘려 덮음 — 상자 안은 완전히 덮고, 위·오른쪽 바깥으로 부드럽게 이어 붙임."""
    x0, y0, x1, y1 = box
    f = feather
    X0, Y0, X1, Y1 = x0, y0 - f, x1 + f, y1
    src = img[y0 - 30:y0 - 8, x0:X1]
    fill = np.asarray(Image.fromarray(src).resize((X1 - X0, Y1 - Y0), Image.Resampling.BICUBIC)).astype(np.float32)
    ys = np.arange(Y0, Y1)[:, None]; xs = np.arange(X0, X1)[None, :]
    ay = np.clip((ys - Y0) / f, 0, 1)
    ax = np.clip((X1 - 1 - xs) / f, 0, 1)
    a = (ay * ax)[..., None]
    img[Y0:Y1, X0:X1] = np.clip(fill * a + img[Y0:Y1, X0:X1] * (1 - a), 0, 255).astype(np.uint8)
    return img

def load_images():
    raw = {}
    for k in KEYS:
        p = os.path.join(HERE, f"{EP}_{k}.png")
        if not os.path.exists(p):
            jp = os.path.join(HERE, f"{EP}_{k}.jpg")
            p = jp if os.path.exists(jp) else p
        raw[k] = np.asarray(Image.open(p).convert("RGB"))
    out = {}
    for k in KEYS:
        a = raw[k]
        if a.shape[0] != 2048 or a.shape[1] != 2048:
            a = np.asarray(Image.fromarray(a).resize((2048, 2048), Image.Resampling.LANCZOS))
        c = _detect_crop(a) or CROP_DEFAULT
        side = min(c[2] - c[0], c[3] - c[1]) - 4
        c = (c[0] + 2, c[1] + 2, c[0] + 2 + side, c[1] + 2 + side)
        im = Image.fromarray(a).crop(c).resize((SRC, SRC), Image.Resampling.LANCZOS)
        out[k] = np.asarray(im).copy()
    for k, boxes in LOGO_BOXES.items():
        for b in boxes: out[k] = _inpaint_box(out[k], b)
    out["base"] = _cover_label(out["base"], LABEL_BOX)
    # 작은 ✦: 바닥만 있는 step2·step3는 옆 바닥 결로, 슬리퍼 옆인 base·step1은 정리된 step2의 같은 자리로
    for k in ("step2", "step3"):
        out[k] = _clone_patch(out[k], STAR_S[0], STAR_S[1], STAR_S[2], -150, 0)
    for k in ("base", "step1"):
        out[k] = _patch_from(out[k], out["step2"], STAR_S[0], STAR_S[1], STAR_S[2] - 6)
    out["step1"] = _patch_from(out["step1"], out["base"], STAR_B[0], STAR_B[1], STAR_B[2])
    out["step3"] = _clone_patch(out["step3"], STAR_B[0], STAR_B[1], STAR_B[2], -190, 0)
    if os.environ.get("SAVE_CLEAN"):
        for k in KEYS: Image.fromarray(out[k]).save(os.path.join(HERE, f"_clean_{k}.png"))
    return {k: Image.fromarray(v) for k, v in out.items()}

IMG = load_images()

def load_depth(base):
    """E23: 깊이 지도(0=멀리, 1=가까이). 벽(가장 먼 쪽) 기준으로 가까운 가구가 반대 방향으로 조금씩."""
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
    d = cv2.GaussianBlur(d, (0, 0), 12)
    dref = float(np.median(d[200:1000, 200:1200]))     # 벽
    print(f"깊이 지도 준비 완료 (벽 깊이 {dref:.2f})")
    return d.astype(np.float32), dref

DEPTH, DREF = load_depth(np.asarray(IMG["base"])) if FX else (None, 0.0)

# ---------------- 나레이션 ----------------
SCRIPT = {
    "hook":  [("Small room, too much stuff?", "*Small room*, too much stuff?"),
              ("Try these 3 hidden storage spots.", "Try these *3 hidden storage spots*.")],
    "s1":    [("Step one. Use the space under your bed.", "Use the space *under your bed*."),
              ("Low boxes hold things you don't use every day.", "*Low boxes* hold things you don't use every day.")],
    "s2":    [("Step two. Use the back of your door.", "Use the *back of your door*."),
              ("An over-the-door organizer holds shoes and small things.", "An *over-the-door organizer* holds shoes and small things.")],
    "s3":    [("Step three. Pick furniture with storage inside.", "Pick furniture with *storage inside*."),
              ("A storage ottoman is a seat that hides your blankets.", "A *storage ottoman* is a seat that hides your blankets.")],
    "sum":   [("Under the bed.", None), ("Behind the door.", None), ("Inside the ottoman.", None)],
    "end":   [("Try these 3, and you'll free up your floor.",
               "Try these 3, and you'll *free up your floor*.")],
    "cta":   [("Save this for later.", "*Save this* for later.")],
}
ORDER = ["hook", "s1", "s2", "s3", "sum", "end", "cta"]
SEG_LEAD = {"hook": 0.0, "s1": 0.15, "s2": 0.15, "s3": 0.15, "sum": 0.45, "end": 0.4, "cta": 0.0}
SEG_PAUSE = {"sum": 0.4}
SEG_EXTRA = {"s1": 0.20, "s2": 0.20, "s3": 0.20} if FX else {}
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

# ---------------- 카메라 (원본 2048 좌표: 중심 x, 중심 y, 높이) ----------------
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
    h = min(h, SRC); w = h * ASP
    x0, y0 = cx - w / 2, cy - h / 2
    x0 = min(max(0, x0), SRC - w); y0 = min(max(0, y0), SRC - h)
    return (x0, y0, x0 + w, y0 + h)

def lerp_cam(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k,
            math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * k))

def cam_top(cx, y0, h):
    """윗변 y0, 높이 h 인 카메라."""
    return (cx, y0 + h / 2, h)

FULL = (1024, 1024, 2048)
FULL_PUSH = (1040, 1060, 1900)
HOOK0 = (1060, 1120, 1700)                 # 시험본 첫 프레임 — 조금 다가간 상태에서 시작
S1_A = cam_top(560, 1048, 1000)             # 침대 아래 + 앞 바닥(아래 끝에 붙음 — 침대 아래 틈이 자막 위로)
S1_B = cam_top(450, 1148, 900)              # 상자(둘째 문장)
S2_A = cam_top(1590, 280, 1500)            # 문 전체
S2_B = cam_top(1590, 230, 1400)            # 정리함(둘째 문장)
S3_A = cam_top(1155, 860, 1150)            # 의자 + 이불 더미
S3_B = cam_top(1155, 900, 1000)            # 오토만(둘째 문장)
END_A = (1024, 1024, 2048)
END_B = (1040, 1060, 1880)

def view_r(img_key, r):
    return IMG[img_key].resize((AREA_W, AREA_H), Image.Resampling.LANCZOS, box=r)

def blend(a, b, k):
    if k <= 0: return a
    if k >= 1: return b
    return Image.blend(a, b, k)

# ---------------- 연출 효과 ----------------
_grid = {}
def _xy(w, h):
    if (w, h) not in _grid:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        _grid[(w, h)] = (xx, yy)
    return _grid[(w, h)]

def parallax(fr, r, t):
    """E23: 넓은 화면에서만. 벽을 기준(0 이동)으로 가까운 가구·바닥이 반대 방향으로 조금씩."""
    if DEPTH is None: return fr
    x0, y0, x1, y1 = r
    w = clamp01(((x1 - x0) - 1350) / 350)
    a = PAR_AMP * w * math.sin(2 * math.pi * t / 7.0)
    if abs(a) < 0.3: return fr
    import cv2
    CW, CH = fr.size
    sx, sy = (x1 - x0) / CW, (y1 - y0) / CH
    xx, yy = _xy(CW, CH)
    dc = cv2.remap(DEPTH, (xx * sx + x0).astype(np.float32), (yy * sy + y0).astype(np.float32), cv2.INTER_LINEAR)
    dx = (dc - DREF) * a
    arr = np.asarray(fr.convert("RGB"))
    out = cv2.remap(arr, xx + dx, yy + 0.3 * dx, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(out)

def cam_pos(cam):
    x0, y0, x1, y1 = rect_of(cam); s = AREA_W / (x1 - x0)
    return np.array([(1024 - x0) * s, (1024 - y0) * s, s])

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

def highlight(fr, r, box, a):
    """설명 부위 청록 테두리 + 바깥 살짝 어둡게(원본 좌표 box → 화면)."""
    if a <= 0.005: return fr
    x0, y0, x1, y1 = r
    s = AREA_W / (x1 - x0)
    bx0, by0 = (box[0] - x0) * s, (box[1] - y0) * s
    bx1, by1 = (box[2] - x0) * s, (box[3] - y0) * s
    fr = fr.convert("RGBA")
    dim = Image.new("RGBA", fr.size, (0, 0, 0, int(95 * a)))
    m = Image.new("L", fr.size, 255)
    ImageDraw.Draw(m).rounded_rectangle((bx0, by0, bx1, by1), radius=P(14), fill=0)
    m = m.filter(ImageFilter.GaussianBlur(P(4)))
    fr.paste(Image.alpha_composite(fr, dim), (0, 0), m)
    ov = Image.new("RGBA", fr.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((bx0, by0, bx1, by1), radius=P(14), outline=ACCENT + (int(255 * a),), width=P(4))
    fr.alpha_composite(ov)
    return fr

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

def title_runs(line):
    """'YOUR APPS KNOW *MORE THAN YOU THINK*' → [(글자, 강조여부), ...] (단어 사이 공백 포함)"""
    runs = []
    for wi, wd in enumerate(parse_marked(line.strip())):
        if wi:
            runs.append((" ", runs[-1][1] and wd[0][1]))
        runs += wd
    return runs

def draw_title(d):
    # 상단 제목: *별표* 사이는 노란 강조(TITLE_ACCENT) — 궁금증을 만드는 부분에 색 (2026-10-15)
    lines = [title_runs(l) for l in TITLE.split("|")]
    plain = ["".join(t for t, _ in l) for l in lines]
    size = 66
    while size > 40 and max(font(FONT_XB, P(size)).getlength(p) for p in plain) > P(640):
        size -= 1
    f = font(FONT_XB, P(size))
    lh = int(P(size) * 1.18)
    y = (TOP - lh * len(lines)) / 2 + P(6)
    for l, p in zip(lines, plain):
        x = (W - f.getlength(p)) / 2
        for t, acc in l:
            d.text((x, y), t, font=f, fill=(TITLE_ACCENT if acc else (255, 255, 255)) + (255,))
            x += f.getlength(t)
        y += lh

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

def caption_img(lines_text, size=P(42), maxw=P(632)):   # 632: 'Use the space under your bed.'이 한 줄에 들어가게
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
    draw_title(d)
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
SUM_ROWS = ["Under the bed: low boxes", "Back of the door: an organizer", "Furniture with storage inside"]
SUM_T1, SUM_T2 = "3 hidden storage spots", "for a small room"
THUMB_BOX = [("step1", (40, 1478, 800, 2048)), ("step2", (1360, 560, 1820, 905)), ("step3", (930, 1180, 1420, 1548))]
PAPER = (247, 244, 236)
TXT = (28, 33, 38)

def sum_thumbs(size):
    return [IMG[k].crop(b).resize(size, Image.Resampling.LANCZOS) for k, b in THUMB_BOX]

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
    def l2(seg): return L(seg, 1)["start"]
    def l2e(seg): return L(seg, 1)["start"] + L(seg, 1)["dur"]
    CAM = {"s1": (S1_A, S1_B), "s2": (S2_A, S2_B), "s3": (S3_A, S3_B)}
    PREV = {"s1": "base", "s2": "step1", "s3": "step2"}
    NEXT = {"s1": "step1", "s2": "step2", "s3": "step3"}

    # ---- 카메라 키프레임 (시각, 위치, 움직임 방식) ----
    hook_end = segs["hook"]["end"]
    if FX:
        K = [(0.0, HOOK0, "lin"), (0.85, FULL, "out"), (hook_end, FULL_PUSH, "lin")]
        for s in ("s1", "s2", "s3"):
            A_, B_ = CAM[s]; t0, t1 = segs[s]["start"], segs[s]["end"]
            m = l2(s) - 0.55
            # STEP이 바뀔 때만 빠른 휩, 같은 STEP 안의 구도 변화·물러나기는 천천히(2026-10-14 피드백)
            K += [(t0 + 0.38, A_, "whip"), (m, A_, "lin"), (m + SLOW_DOWN, B_, "fast"), (t1, B_, "lin")]
        K += [(segs["end"]["start"] + 0.2, END_A, "fast"), (segs["cta"]["end"], END_B, "lin")]
    else:
        K = [(0.0, FULL, "lin"), (hook_end, FULL_PUSH, "lin")]
        for s in ("s1", "s2", "s3"):
            A_, B_ = CAM[s]; t0, t1 = segs[s]["start"], segs[s]["end"]
            m = l2(s) - 0.40
            K += [(t0 + 1.1, A_, "fast"), (m, A_, "lin"), (m + 1.2, B_, "fast"), (t1, B_, "lin")]
        K += [(segs["end"]["start"] + 0.9, END_A, "fast"), (segs["cta"]["end"], END_B, "lin")]

    def cam_at(t):
        if t <= K[0][0]: return K[0][1]
        for (ta, ca, _), (tb, cb, mode) in zip(K, K[1:]):
            if ta <= t < tb:
                return lerp_cam(ca, cb, EASES[mode]((t - ta) / max(1e-6, tb - ta)))
        return K[-1][1]

    def seg_of(t): return next((s for s in ORDER if segs[s]["start"] <= t < segs[s]["end"]), "cta")

    def scene(seg, t, blur=True, hl=True):
        cam = cam_at(t)
        r = rect_of(cam)
        if seg == "hook":
            k = ease((t - 0.9) / 0.7)                      # 결과 먼저: 어수선 → 깨끗
            fr = blend(view_r("base", r), view_r("step3", r), k)
        elif seg in ("s1", "s2", "s3"):
            t0 = segs[seg]["start"]
            a_img, b_img = PREV[seg], NEXT[seg]
            fr = blend(view_r(a_img, r), view_r(b_img, r), ease((t - (l2(seg) + 0.10)) / 0.65))
            if seg == "s1":                                 # 훅의 깨끗한 방 → 어수선한 방으로(카메라 이동 중)
                k0 = ease((t - (t0 + 0.05)) / 0.6)
                if k0 < 1: fr = blend(view_r("step3", r), fr, k0)
            if hl:
                t1 = segs[seg]["end"]
                a = ease((t - (t0 + (0.5 if FX else 1.3))) / 0.3) * (1 - ease((t - (t1 - 0.4)) / 0.3))
                fr = highlight(fr, r, HL[seg], a)
        else:   # end, cta: 어수선 → 깨끗
            e0 = segs["end"]["start"]
            fr = blend(view_r("base", r), view_r("step3", r), ease((t - (e0 + 0.7)) / 0.8))
        if FX:
            fr = parallax(fr, r, t)
            if blur and t >= 1.0 / FPS:
                p1, p0 = cam_pos(cam), cam_pos(cam_at(t - 1.0 / FPS))
                fr = motion_blur(fr, (p1 - p0)[:2])
        return fr.convert("RGBA")

    s3_last = scene("s3", segs["s3"]["end"] - 1e-3, blur=False, hl=False)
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
        seg = seg_of(t)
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

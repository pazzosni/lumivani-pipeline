# 1028-01 이미지 전용 연출 (make_motion_1027.py 기반) — 정지 그림으로 구간 영상(VH·V1·V2·V3) 만들기
#  - 카메라: 같은 장면 그림끼리는 좌표가 같으므로, 그림이 바뀌어도 카메라 이동은 이어짐
#  - 포즈 스냅: 그림 교체는 컷 + 0.12초 살짝 확대 튐(punch) / 놀람은 흔들림(shake)
#  - 깜빡임: _bl 그림에서 '눈 부분만' 잘라 원본에 0.1초 덮음 → 배경 질감이 떨리지 않음
#  - 1028-01 효과: (일렁임 왜곡은 어지러움 유발 → 사용 안 함) 뒤적일 때 서랍에서 작은 먼지 퐁 / 상자에 떨어질 때 먼지 퐁 / 정리 완료 청록 반짝임 / 팬 김 / 손 흔들기(s3c↔s3c2 + 발 회전)
# 출력: 720x1280, 24fps (Flow 영상과 같은 규격). 조립 스크립트는 가운데 띠(CROP_Y=381)만 씀
# 사용법(편 폴더, Git Bash):  python make_motion_1028.py vh   → 1028-01_vh.mp4
#                              python make_motion_1028.py all  → 만들 수 있는 구간 모두
import os, sys, math, subprocess
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
EP = "1028-01"
W, H, FPS = 720, 1280, 24
IW, IH = 1536, 2752                      # 좌표 기준 크기(2K 다운로드). 다른 크기면 이 크기로 맞춰 읽음
BAND = (1158 / 1080)                     # 화면에 실제로 보이는 띠의 세로/가로 비
ORANGE = np.array([1.0, 0.42, 0.12], np.float32)
TEAL = np.array([0.25, 0.85, 0.80], np.float32)

# ---------------------------------------------------------------- 그림 읽기
_cache = {}
def img(name):
    if name in _cache: return _cache[name]
    for ext in (".jpg", ".png"):
        p = os.path.join(HERE, f"{EP}_{name}{ext}")
        if os.path.exists(p): break
    else:
        raise FileNotFoundError(f"{EP}_{name}.jpg 없음")
    im = Image.open(p).convert("RGB")
    if im.size != (IW, IH): im = im.resize((IW, IH), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255.0
    _cache[name] = a
    return a

def blink_patch(base, bl, box):
    """눈 부분만 덮기 — box(x0,y0,x1,y1) 안에서 부드러운 타원 마스크"""
    x0, y0, x1, y1 = box
    out = base.copy()
    hh, ww = y1 - y0, x1 - x0
    yy, xx = np.mgrid[0:hh, 0:ww]
    m = 1 - np.clip((((xx - ww / 2) / (ww / 2)) ** 2 + ((yy - hh / 2) / (hh / 2)) ** 2 - 0.55) / 0.45, 0, 1)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 6)[..., None]
    out[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - m) + bl[y0:y1, x0:x1] * m
    return out

# ---------------------------------------------------------------- 보조 함수
def ease(x):            # 0..1 부드럽게
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def ease_out(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3

def cam_at(keys, t):
    """keys: [(t, cx, cy, vw), ...] 사이를 부드럽게 보간"""
    if t <= keys[0][0]: return keys[0][1:]
    for (ta, *a), (tb, *b) in zip(keys, keys[1:]):
        if t <= tb:
            u = ease((t - ta) / (tb - ta)) if tb > ta else 1
            return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
    return keys[-1][1:]

def warp(src, cx, cy, vw, dx=0.0, dy=0.0):
    s = W / vw
    M = np.float32([[s, 0, W / 2 - s * cx + dx], [0, s, H / 2 - s * cy + dy]])
    out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_REPLICATE)
    return out, M

def rect_to_plate(M, r):
    x0, y0, x1, y1 = r
    p0 = M @ np.array([x0, y0, 1.0]); p1 = M @ np.array([x1, y1, 1.0])
    return p0[0], p0[1], p1[0], p1[1]

def glow(frame, pr, amount, color=ORANGE, spread=1.0):
    if amount <= 0.001: return frame
    x0, y0, x1, y1 = pr
    m = np.zeros((H, W), np.float32)
    cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), 1.0, thickness=max(2, int((x1 - x0) * 0.08)))
    m = cv2.GaussianBlur(m, (0, 0), max(4, (x1 - x0) * 0.18 * spread))
    m = m / (m.max() + 1e-6) * amount
    g = m[..., None] * color[None, None, :]
    return 1 - (1 - frame) * (1 - g)            # screen 합성

def shimmer(frame, pr, amp, t):
    """폰 주변·위쪽만 물결처럼 흔들리는 열 아지랑이"""
    if amp <= 0.05: return frame
    x0, y0, x1, y1 = pr
    pw, ph = x1 - x0, y1 - y0
    bx0, bx1 = int(max(0, x0 - pw * 0.6)), int(min(W, x1 + pw * 0.6))
    by0, by1 = int(max(0, y0 - ph * 0.9)), int(min(H, y0))
    if bx1 <= bx0 or by1 <= by0: return frame
    yy, xx = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
    cxp = (x0 + x1) / 2
    # 폰 몸체는 건드리지 않음 — 폰 윗변보다 위쪽 공기만 흔듦(폰 모양이 찌그러지면 찐빠)
    wmask = np.exp(-((xx - cxp) / (pw * 0.9)) ** 2) * np.clip((y0 - pw * 0.04 - yy) / (ph * 0.12), 0, 1) * np.clip((yy - by0) / (ph * 0.3), 0, 1)
    dx = amp * np.sin(yy / 9.0 - t * 9.0) * wmask
    dy = amp * 0.4 * np.sin(xx / 13.0 + t * 7.0) * wmask
    sub = cv2.remap(frame, (xx + dx).astype(np.float32), (yy + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    out = frame.copy(); out[by0:by1, bx0:bx1] = sub
    return out

_rng = np.random.default_rng(1028)
_steam_seeds = [(_rng.random(), _rng.random(), _rng.random()) for _ in range(28)]
def steam(frame, pr, amount, t):
    if amount <= 0.01: return frame
    x0, y0, x1, y1 = pr
    pw, ph = x1 - x0, y1 - y0
    layer = np.zeros((H, W), np.float32)
    for (a, b, c) in _steam_seeds:
        life = 1.6 + c
        age = ((t + a * life * 3) % life) / life           # 0..1
        x = x0 + pw * (0.1 + 0.8 * b) + math.sin(age * 6 + a * 10) * pw * 0.12
        y = y0 + ph * 0.05 - age * ph * 0.9
        r = pw * (0.06 + 0.14 * age)
        al = math.sin(math.pi * age) * 0.5
        cv2.circle(layer, (int(x), int(y)), max(2, int(r)), al, -1, lineType=cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer, (0, 0), max(3, pw * 0.07)) * amount
    return frame * (1 - layer[..., None]) + np.float32(0.97) * layer[..., None]

def sun_breath(frame, amount, t):
    """오른쪽 위에서 들어오는 햇빛이 숨 쉬듯 밝아졌다 어두워짐"""
    if amount <= 0.001: return frame
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    m = np.clip((xx / W) * 0.9 + (1 - yy / H) * 0.4 - 0.35, 0, 1) ** 1.5
    a = amount * (0.5 + 0.5 * math.sin(2 * math.pi * t / 2.6))
    g = (m * a)[..., None] * np.array([1.0, 0.85, 0.55], np.float32)[None, None, :]
    return 1 - (1 - frame) * (1 - g)

def sparkle(frame, pr, u):
    """식은 폰: 청록 반짝임 1회 (u: 0..1)"""
    if not (0 < u < 1): return frame
    a = math.sin(math.pi * u)
    return glow(frame, pr, 0.55 * a, TEAL, spread=0.7)

def to_band_preview(frames_path, out_path):
    # 미리보기용: 조립 때 실제로 보이는 가운데 띠만 잘라 보여 줌
    cy = 381 * H / 1920
    bh = 1158 * H / 1920
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", frames_path, "-vf",
                    f"crop={W}:{int(bh)//2*2}:0:{int(cy)},scale=1080:-2:flags=lanczos",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", out_path], check=True)


# ---------------------------------------------------------------- 1028-01 전용 효과
def jiggle(frame, pr, amp, t):
    """엉망 서랍: 서랍 안쪽 물건만 아주 살짝 들썩임 (0.5초 주기, 1~2px)"""
    if amp <= 0.05: return frame
    x0, y0, x1, y1 = [int(v) for v in pr]
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0: return frame
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    ex = np.clip(np.minimum(xx - x0, x1 - xx) / 25.0, 0, 1) * np.clip(np.minimum(yy - y0, y1 - yy) / 25.0, 0, 1)
    ph = 2 * math.pi * t / 0.5
    dx = amp * np.sin(ph + xx / 37.0) * ex
    dy = amp * 0.8 * np.cos(ph * 1.3 + yy / 29.0 + xx / 51.0) * ex
    sub = cv2.remap(frame, (xx + dx).astype(np.float32), (yy + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    out = frame.copy(); out[y0:y1, x0:x1] = sub
    return out

_dust = [(_rng.random(), _rng.random(), _rng.random()) for _ in range(16)]
def puff(frame, pr, u):
    """상자에 떨어질 때 먼지 퐁 1회 (u: 0..1, 0.5초)"""
    if not (0 <= u < 1): return frame
    x0, y0, x1, y1 = pr
    cx, cy, pw = (x0 + x1) / 2, y0 + (y1 - y0) * 0.15, (x1 - x0)
    layer = np.zeros((H, W), np.float32)
    for (a, b, c) in _dust:
        ang = math.pi * (1.05 + 0.9 * a)                 # 위쪽 반원으로 퍼짐
        dist = pw * (0.15 + 0.45 * b) * ease_out(u)
        x = cx + math.cos(ang) * dist; y = cy + math.sin(ang) * dist * 0.7
        r = pw * (0.05 + 0.06 * c) * (0.6 + 0.8 * u)
        cv2.circle(layer, (int(x), int(y)), max(2, int(r)), 1.0, -1, lineType=cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer, (0, 0), max(2, pw * 0.04)) * (0.55 * (1 - u))
    col = np.array([0.86, 0.80, 0.72], np.float32)
    return frame * (1 - layer[..., None]) + col[None, None, :] * layer[..., None]

def steam_up(frame, pr, amount, t):
    """팬 김: 팬 위 공기에서만 위로 올라감 (팬·루미는 왜곡하지 않음)"""
    return steam(frame, pr, amount, t)

def paw_rotate(src, box, pivot, deg):
    """흔드는 발만 pivot(손목) 기준으로 살짝 회전 — 부드러운 마스크로 원본에 덮음"""
    if abs(deg) < 0.05: return src
    x0, y0, x1, y1 = box
    px, py = pivot
    R = cv2.getRotationMatrix2D((float(px), float(py)), deg, 1.0)
    rot = cv2.warpAffine(src, R, (IW, IH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    hh, ww = y1 - y0, x1 - x0
    yy, xx = np.mgrid[0:hh, 0:ww]
    m = 1 - np.clip((((xx - ww / 2) / (ww / 2)) ** 2 + ((yy - hh / 2) / (hh / 2)) ** 2 - 0.45) / 0.55, 0, 1)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 10)[..., None]
    out = src.copy()
    out[y0:y1, x0:x1] = src[y0:y1, x0:x1] * (1 - m) + rot[y0:y1, x0:x1] * m
    return out

# ---------------------------------------------------------------- 구간 설계
# 좌표는 2K 그림(1536x2752) 기준. 화면에 보이는 띠 높이 ≈ 카메라 폭(vw) x 1.07
# fx 상자 = 효과가 붙는 자리 (x0, y0, x1, y1)
SEG = {}

EYE_H1 = (830, 790, 1150, 950)
EYE_S1C = (950, 850, 1280, 1030)
EYE_S2C = (420, 600, 790, 810)
EYE_S3C = (810, 720, 1210, 910)
PAW_S3C = (1130, 830, 1450, 1160)

SEG["vh"] = dict(
    dur=8.0,
    shots=[(0.0, 2.4, "h1", "room"), (2.4, 3.6, "h1b", "room"), (3.6, 5.0, "hcu", "cu"), (5.0, 8.0, "h2", "room")],
    cams={
        # 서랍 전체 → 루미·서랍 쪽으로 한 방향으로 천천히 밀기
        "room": [(0.0, 768, 1420, 1536), (3.6, 790, 1380, 1400), (5.0, 800, 1360, 1360), (8.0, 820, 1330, 1280)],
        # 인서트 진입: 0.4초에 약 10% (기존 기준)
        "cu":   [(3.6, 768, 1500, 1536), (4.0, 768, 1520, 1390), (5.0, 768, 1530, 1350)],
    },
    fx={"h1": (40, 1320, 1000, 2600), "h1b": (40, 1320, 1000, 2600), "h2": (40, 1320, 1000, 2600), "hcu": (150, 500, 1400, 2500)},
    blinks=[("h1", "h1_bl", EYE_H1, 1.55, 1.65)],
    punch=[2.4, 5.0],
    shake=[(5.0, 0.25, 7.0)],                      # 엉킨 고무줄 꺼낸 순간 1번만
    # 화면을 휘게 하는 효과 없음. 뒤적이는 순간에만 서랍 속에서 작은 먼지 퐁(입자만, 그림은 그대로)
    box={"h1b": (380, 1500, 760, 1780), "hcu": (600, 1550, 1100, 1950)},
    puffs=[(2.55, "h1b"), (3.05, "h1b"), (4.05, "hcu"), (4.55, "hcu")],
)

SEG["v1"] = dict(
    dur=7.4,                                        # 10초 → 7.4초: "extra duplicates" 뒤 빈 시간 절반으로
    shots=[(0.0, 2.0, "s1a", "room"), (2.0, 3.4, "s1ab", "room"), (3.4, 4.8, "s1cu_toss", "cu"),
           (4.8, 5.5, "s1b", "room"), (5.5, 7.4, "s1c", "room")],
    cams={
        # 루미 얼굴~바닥 상자까지 보이게, 한 방향(오른쪽 아래 상자 쪽)으로 천천히
        "room": [(0.0, 760, 1420, 1536), (5.5, 790, 1470, 1470), (7.4, 805, 1480, 1440)],
        "cu":   [(3.4, 768, 1376, 1536), (3.8, 768, 1400, 1390), (4.8, 768, 1410, 1350)],
    },
    fx={"s1a": (40, 720, 820, 1180), "s1ab": (40, 720, 820, 1180), "s1b": (1190, 1960, 1520, 2300),
        "s1c": (40, 760, 820, 1180), "s1cu_toss": (300, 650, 1300, 1950)},
    box={"s1c": (1190, 1960, 1520, 2300)},
    puffs=[(5.5, "s1c")],                           # 뒤집개가 상자에 쏙 → 먼지 퐁
    blinks=[("s1c", "s1c_bl", EYE_S1C, 6.50, 6.60)],
    punch=[2.0, 4.8, 5.5],
    shake=[],
    sparkles=[(5.5, "s1c")],                        # 조리대가 정리됨 → 청록 반짝임
)

SEG["v2"] = dict(
    dur=10.0,
    shots=[(0.0, 1.8, "s2a", "room"), (1.8, 3.4, "s2ab", "room"), (3.4, 5.2, "s2b", "room"),
           (5.2, 6.6, "s2cu_knife", "cu"), (6.6, 10.0, "s2c", "room")],
    cams={
        # 루미 얼굴 + 트레이 전체에서 시작해 트레이 쪽으로 천천히
        "room": [(0.0, 768, 1330, 1536), (6.6, 780, 1350, 1450), (10.0, 790, 1340, 1400)],
        "cu":   [(5.2, 768, 1400, 1536), (5.6, 768, 1420, 1390), (6.6, 768, 1430, 1350)],
    },
    fx={"s2a": (180, 1250, 1450, 2350), "s2ab": (180, 1250, 1450, 2350), "s2b": (180, 1250, 1450, 2350),
        "s2c": (180, 1250, 1450, 2350), "s2cu_knife": (150, 600, 1300, 2500)},
    blinks=[("s2c", "s2c_bl", EYE_S2C, 8.00, 8.10)],
    punch=[1.8, 3.4, 6.6],
    shake=[],
    sparkles=[(6.6, "s2c")],                        # 칸마다 정리 끝 → 청록 반짝임
)

SEG["v3"] = dict(
    dur=10.0,
    shots=[(0.0, 1.8, "s3a", "room"), (1.8, 3.2, "s3cu_drawer", "cu"), (3.2, 5.4, "s3b", "room"), (5.4, 10.0, "s3c", "room")],
    cams={
        # 레인지·서랍·루미 전체에서 시작해 얼굴·팬 쪽으로 한 방향으로 천천히
        "room": [(0.0, 768, 1260, 1536), (5.4, 740, 1200, 1440), (10.0, 720, 1160, 1380)],
        "cu":   [(1.8, 768, 1376, 1536), (2.2, 768, 1420, 1390), (3.2, 768, 1440, 1350)],
    },
    fx={"s3a": (130, 1060, 600, 1220), "s3b": (130, 1040, 630, 1260), "s3c": (130, 1040, 630, 1260),
        "s3cu_drawer": (230, 0, 1330, 400)},
    blinks=[("s3c", "s3c_bl", EYE_S3C, 7.40, 7.50)] +
           [("s3c", "s3c2", PAW_S3C, 5.4 + 0.5 * k + 0.25, 5.4 + 0.5 * k + 0.5) for k in range(10)],
    wave=dict(name="s3c", start=5.4, box=PAW_S3C, pivot=(1250, 1150), deg=6.0, period=0.5),
    punch=[1.8, 3.2, 5.4],
    shake=[],
    sparkles=[(5.4, "s3c")],                        # 바로 꺼내 쓴 뒤집개 → 청록 반짝임(팬 쪽)
    steam=lambda t, n: {"s3a": 0.9, "s3b": 0.7, "s3c": 0.8, "s3cu_drawer": 0.0}[n],
)

def render(key):
    sp = SEG[key]
    out = os.path.join(HERE, f"{EP}_{key}.mp4")
    n = int(round(sp["dur"] * FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        shot = next(s for s in sp["shots"] if s[0] <= t < s[1] or s is sp["shots"][-1])
        t0, t1, name, camkey = shot
        src = img(name)
        wv = sp.get("wave")
        if wv and name == wv["name"] and t >= wv["start"]:
            ph = ((t - wv["start"]) / wv["period"]) % 1.0
            src = paw_rotate(src, wv["box"], wv["pivot"], wv["deg"] * (1 if ph < 0.5 else -1))
        for (bn, bl, box, ta, tb) in sp.get("blinks", []):
            if bn == name and ta <= t < tb: src = blink_patch(src, img(bl), box)
        cx, cy, vw = cam_at(sp["cams"][camkey], t)
        for tp in sp.get("punch", []):              # 도착 순간 살짝 확대 튐
            if 0 <= t - tp < 0.12: vw /= 1 + 0.035 * (1 - (t - tp) / 0.12)
        dx = dy = 0.0
        for (ts, d, a) in sp.get("shake", []):
            if 0 <= t - ts < d:
                k = 1 - (t - ts) / d
                dx += a * k * math.sin((t - ts) * 95); dy += a * 0.6 * k * math.cos((t - ts) * 77)
        fr, M = warp(src, cx, cy, vw, dx, dy)
        pr = rect_to_plate(M, sp["fx"][name])
        get = lambda k: sp[k](t, name) if k in sp else 0.0
        fr = steam_up(fr, pr, get("steam"), t)
        for (ts, nm) in sp.get("puffs", []):
            if nm == name: fr = puff(fr, rect_to_plate(M, sp["box"][nm]), (t - ts) / 0.5)
        for (ts, nm) in sp.get("sparkles", []):
            if nm == name: fr = sparkle(fr, pr, (t - ts) / 0.6)
        p.stdin.write((np.clip(fr, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    print(f"OK {out}")
    return out

if __name__ == "__main__":
    keys = sys.argv[1:] or ["vh"]
    if keys == ["all"]: keys = list(SEG)
    for k in keys:
        o = render(k)
        to_band_preview(o, os.path.join(HERE, f"_preview_{EP}_{k}.mp4"))

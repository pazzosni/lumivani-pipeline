# 1027-01 이미지 전용 연출 — 정지 그림으로 구간 영상(VH·V1·V2·V3) 만들기
#  - 카메라: 같은 장면 그림끼리는 좌표가 같으므로, 그림이 바뀌어도 카메라 이동은 이어짐
#  - 포즈 스냅: 그림 교체는 컷 + 0.12초 살짝 확대 튐(punch) / 놀람은 흔들림(shake)
#  - 깜빡임: _bl 그림에서 '눈 부분만' 잘라 원본에 0.1초 덮음 → 배경 질감이 떨리지 않음
#  - 뜨거운 폰: 붉은 빛 맥박 + 열 아지랑이(물결 왜곡) + 김 입자
# 출력: 720x1280, 24fps (Flow 영상과 같은 규격). 조립 스크립트는 가운데 띠(CROP_Y=381)만 씀
# 사용법(편 폴더, Git Bash):  python make_motion_1027.py vh   → 1027-01_vh.mp4
#                              python make_motion_1027.py all  → 만들 수 있는 구간 모두
import os, sys, math, subprocess
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
EP = "1027-01"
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

_rng = np.random.default_rng(1027)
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

# ---------------------------------------------------------------- 구간 설계
# 좌표는 2K 그림(1536x2752) 기준. 폰 상자 = (x0, y0, x1, y1)
SEG = {}

SEG["vh"] = dict(
    dur=8.0,
    # 샷: (시작, 끝, 그림, 카메라계열)
    shots=[(0.0, 2.4, "h1", "room"), (2.4, 3.4, "h1b", "room"), (3.4, 4.8, "h2", "room"),
           (4.8, 6.2, "hcu", "cu"), (6.2, 8.0, "h2", "room")],
    cams={
        "room": [(0.0, 780, 1250, 1480), (2.4, 800, 1210, 1290), (3.4, 805, 1200, 1220),
                 (4.8, 805, 1200, 1200), (6.2, 805, 1200, 1200), (8.0, 790, 1230, 1340)],
        "cu":   [(4.8, 768, 1230, 1536), (5.2, 768, 1180, 1400), (6.2, 768, 1160, 1340)],
    },
    phone={"h1": (820, 980, 984, 1336), "h1b": (826, 985, 990, 1340),
           "h2": (864, 1040, 1030, 1410), "hcu": (474, 1120, 1064, 2230)},
    blinks=[("h1", "h1_bl", (500, 1040, 770, 1215), 1.50, 1.60)],
    punch=[2.4, 3.4, 6.2],
    shake=[(3.4, 0.25, 9.0)],
    # 효과 강도(시간 함수)
    glow=lambda t, n: {"h1": 0.22 * ease((t - 1.6) / 0.8), "h1b": 0.32, "h2": 0.55, "hcu": 0.35}[n]
                      * (0.8 + 0.2 * math.sin(2 * math.pi * t / 0.8)),
    shim=lambda t, n: {"h1": 0.0, "h1b": 1.2, "h2": 2.6, "hcu": 4.5}[n],
    steam=lambda t, n: {"h1": 0.0, "h1b": 0.0, "h2": 0.8, "hcu": 1.0}[n],
)

SEG["v1"] = dict(
    dur=10.0,
    shots=[(0.0, 1.6, "s1a", "porch"), (1.6, 2.4, "s1ab", "porch"), (2.4, 3.2, "s1ab2", "porch"),
           (3.2, 4.4, "s1b", "porch"), (4.4, 5.8, "s1cu_car", "car"),
           (5.8, 6.4, "s1bc", "porch"), (6.4, 10.0, "s1c", "porch")],
    cams={
        # 벤치 전체에서 시작해 한 방향(루미 쪽)으로만 천천히 다가감
        "porch": [(0.0, 768, 1180, 1536), (5.8, 768, 1170, 1470), (10.0, 660, 1060, 1220)],
        # 인서트 진입: 0.4초에 약 10% 다가간 뒤 천천히 (훅 기준과 같음)
        "car":   [(4.4, 768, 1560, 1536), (4.8, 768, 1620, 1400), (5.8, 768, 1650, 1350)],
    },
    phone={"s1a": (940, 1588, 1460, 1908), "s1ab": (940, 1588, 1460, 1908), "s1ab2": (940, 1588, 1460, 1908),
           "s1b": (680, 1260, 980, 1660), "s1bc": (844, 972, 1084, 1172), "s1c": (448, 1200, 728, 1300),
           "s1cu_car": (350, 1750, 1140, 2190)},
    blinks=[("s1c", "s1c_bl", (230, 650, 470, 785), 7.40, 7.50), ("s1c", "s1c_bl", (230, 650, 470, 785), 9.30, 9.40)],
    punch=[1.6, 2.4, 3.2, 5.8, 6.4],
    shake=[],
    sparkles=[(6.4, "s1c")],
    sun=lambda t, n: 0.07,
    glow=lambda t, n: {"s1a": 0.42, "s1ab": 0.42, "s1ab2": 0.42, "s1b": 0.38, "s1bc": 0.12, "s1c": 0.0, "s1cu_car": 0.35}[n]
                      * (0.8 + 0.2 * math.sin(2 * math.pi * t / 0.8)),
    shim=lambda t, n: {"s1a": 2.2, "s1ab": 2.2, "s1ab2": 2.2, "s1b": 1.8, "s1bc": 0.6, "s1c": 0.0, "s1cu_car": 3.0}[n],
    steam=lambda t, n: 0.0,
)

SEG["v2"] = dict(
    dur=10.0,
    shots=[(0.0, 1.4, "s2a", "bed"), (1.4, 2.8, "s2a2", "bed"), (2.8, 3.4, "s2ab", "bed"),
           (3.4, 5.0, "s2b", "bed"), (5.0, 7.0, "s2c", "bed"), (7.0, 8.4, "s2cu_cool", "cu"),
           (8.4, 10.0, "s2c", "bed")],
    cams={
        # 침대 + 협탁 전체에서 시작해 한 방향(안쪽)으로 천천히
        "bed": [(0.0, 768, 1230, 1536), (10.0, 800, 1185, 1440)],
        # 인서트: 0.4초에 약 10% 다가간 뒤 천천히 (훅 기준)
        "cu":  [(7.0, 768, 1480, 1536), (7.4, 768, 1500, 1390), (8.4, 768, 1510, 1340)],
    },
    phone={"s2a": (660, 1480, 1520, 1920), "s2a2": (660, 1480, 1520, 1920), "s2ab": (628, 1060, 1188, 1680),
           "s2b": (628, 1060, 1188, 1680), "s2c": (800, 1640, 1440, 1900), "s2cu_cool": (684, 1260, 1444, 1780)},
    blinks=[("s2c", "s2c_bl", (500, 780, 900, 950), 6.20, 6.30), ("s2c", "s2c_bl", (500, 780, 900, 950), 9.30, 9.40)],
    punch=[1.4, 2.8, 3.4, 5.0, 8.4],
    shake=[(1.4, 0.25, 6.0)],          # 손 데는 순간 1번만
    sparkles=[(5.0, "s2c")],
    glow=lambda t, n: {"s2a": 0.30, "s2a2": 0.30, "s2ab": 0.28, "s2b": 0.0, "s2c": 0.0, "s2cu_cool": 0.22}[n]
                      * (0.8 + 0.2 * math.sin(2 * math.pi * t / 0.8)),
    shim=lambda t, n: {"s2a": 2.0, "s2a2": 2.0, "s2ab": 1.6, "s2b": 0.0, "s2c": 0.0, "s2cu_cool": 2.6}[n],
    steam=lambda t, n: 0.0,
)

SEG["v3"] = dict(
    dur=10.0,
    shots=[(0.0, 1.6, "s3a", "room"), (1.6, 2.8, "s3cu_apps", "cu"), (2.8, 4.8, "s3b", "room"),
           (4.8, 5.4, "s3bc", "room"), (5.4, 10.0, "s3c", "room")],
    cams={
        # 뜨거운 폰·얼굴 가까이에서 시작해 한 방향(뒤로)으로 천천히 물러나며 탁자까지 보여 줌
        "room": [(0.0, 760, 1230, 1120), (10.0, 760, 1225, 1480)],
        "cu":   [(1.6, 768, 1690, 1536), (2.0, 768, 1690, 1390), (2.8, 768, 1690, 1340)],
    },
    phone={"s3a": (808, 980, 988, 1340), "s3cu_apps": (132, 1060, 1172, 2320), "s3b": (820, 980, 980, 1320),
           "s3bc": (84, 1720, 524, 2000), "s3c": (88, 1720, 528, 2000)},
    blinks=[("s3c", "s3c_bl", (520, 1030, 830, 1210), 7.60, 7.70)] + [("s3c", "s3c2", (880, 930, 1260, 1330), 5.4 + 0.5 * k + 0.25, 5.4 + 0.5 * k + 0.5) for k in range(10)],
    punch=[1.6, 2.8, 4.8, 5.4],
    shake=[],
    sparkles=[(5.4, "s3c")],
    glow=lambda t, n: {"s3a": 0.45, "s3cu_apps": 0.30, "s3b": 0.30 * (1 - ease((t - 2.8) / 1.0)), "s3bc": 0.0, "s3c": 0.0}[n]
                      * (0.8 + 0.2 * math.sin(2 * math.pi * t / 0.8)),
    shim=lambda t, n: {"s3a": 2.6, "s3cu_apps": 3.0, "s3b": 1.6 * (1 - ease((t - 2.8) / 1.0)), "s3bc": 0.0, "s3c": 0.0}[n],
    steam=lambda t, n: 0.0,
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
        pr = rect_to_plate(M, sp["phone"][name])
        get = lambda k: sp[k](t, name) if k in sp else 0.0
        fr = sun_breath(fr, get("sun"), t)
        fr = shimmer(fr, pr, get("shim"), t)
        fr = glow(fr, pr, get("glow"))
        fr = steam(fr, pr, get("steam"), t)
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

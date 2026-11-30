# 1110-01 이미지 전용 연출 (make_motion_1110.py 기반) — 겨울 전 자동차 점검 3가지 — 정지 그림으로 구간 영상(VH·V1·V2·V3) 만들기
#  - 카메라: 같은 장면 그림끼리는 좌표가 같으므로, 그림이 바뀌어도 카메라 이동은 이어짐
#  - 포즈 스냅: 그림 교체는 컷 + 0.12초 살짝 확대 튐(punch) / 놀람은 흔들림(shake)
#  - 깜빡임: _bl 그림에서 '눈 부분만' 잘라 원본에 0.1초 덮음 → 배경 질감이 떨리지 않음
#  - 1030-01 효과: (왜곡 없음 — 입자·빛만) 초인종 소리 동그라미(문) / 선반 그릇·태그 반짝임 / 진짜 촛불 흔들림(밝기만) / LED 은은한 맥동 / 손 흔들기(s3c↔s3c2 diff_patch)
# 출력: 720x1280, 24fps (Flow 영상과 같은 규격). 조립 스크립트는 가운데 띠(CROP_Y=381)만 씀
# 사용법(편 폴더, Git Bash):  python make_motion_1110.py vh   → 1110-01_vh.mp4
#                              python make_motion_1110.py all  → 만들 수 있는 구간 모두
import os, sys, math, subprocess
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
EP = "1110-01"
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

_rng = np.random.default_rng(1029)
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


_diffmask = {}
def diff_patch(base, alt, box, name):
    """두 그림이 실제로 다른 부분(발)만 alt로 덮음 — 얼굴·배경은 그대로 (회전 왜곡 없음)"""
    if name not in _diffmask:
        x0, y0, x1, y1 = box
        d = np.abs(base[y0:y1, x0:x1] - alt[y0:y1, x0:x1]).mean(2)
        m = (cv2.GaussianBlur(d, (0, 0), 3) > 0.06).astype(np.uint8)
        m = cv2.dilate(m, np.ones((15, 15), np.uint8))
        m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5)
        _diffmask[name] = np.clip(m, 0, 1)[..., None]
    x0, y0, x1, y1 = box
    m = _diffmask[name]
    out = base.copy()
    out[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - m) + alt[y0:y1, x0:x1] * m
    return out

# ---------------------------------------------------------------- 1029-01 전용 효과 (출력 좌표: pr = rect_to_plate(M, 원본 상자))
def _blend(frame, layer, color):
    return frame * (1 - layer[..., None]) + np.asarray(color, np.float32)[None, None, :] * layer[..., None]

def arrow(frame, pr, u):
    """시계 클로즈업: 바늘 자리에 청록 회전(반시계) 화살표 반원 1회 (u 0..1 = 0.4초)"""
    if not (0 <= u < 1): return frame
    x0, y0, x1, y1 = pr
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2
    layer = np.zeros((H, W), np.float32)
    sweep = 200 * ease_out(min(1, u * 1.3))
    cv2.ellipse(layer, (int(cx), int(cy)), (int(r), int(r)), 0, -60, -60 - sweep, 1.0, 5, lineType=cv2.LINE_AA)
    ang = math.radians(-60 - sweep); tx, ty = cx + r * math.cos(ang), cy + r * math.sin(ang)
    d = ang - math.pi / 2; L = max(8, r * 0.16)
    p1 = (int(tx + L * math.cos(d + 2.6)), int(ty + L * math.sin(d + 2.6))); p2 = (int(tx + L * math.cos(d - 2.6)), int(ty + L * math.sin(d - 2.6)))
    cv2.fillPoly(layer, [np.array([(int(tx), int(ty)), p1, p2], np.int32)], 1.0, lineType=cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer, (0, 0), 1.0) * (1 - max(0, (u - 0.6) / 0.4)) * 0.95
    return _blend(frame, layer, TEAL)

def rings(frame, pr, u):
    """경보기 테스트: 소리 동그라미 3겹이 퍼짐 (0.6초)"""
    if not (0 <= u < 1): return frame
    x0, y0, x1, y1 = pr
    cx, cy, base = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2
    layer = np.zeros((H, W), np.float32)
    for k in range(3):
        uu = u - k * 0.18
        if uu <= 0: continue
        r = int(base * (0.6 + 1.8 * ease_out(uu))); a = max(0.0, 1 - uu)
        tmp = np.zeros_like(layer)
        cv2.ellipse(tmp, (int(cx), int(cy)), (r, max(2, int(r * 0.55))), 0, 0, 360, 1.0, 4, lineType=cv2.LINE_AA)
        layer = np.maximum(layer, tmp * a)
    layer = cv2.GaussianBlur(layer, (0, 0), 1.5) * 0.75
    return _blend(frame, layer, (1.0, 1.0, 1.0))

def led(frame, pr, u):
    """새 건전지 → 경보기 초록 불빛 1회 (0.3초)"""
    if not (0 <= u < 1): return frame
    x0, y0, x1, y1 = pr
    layer = np.zeros((H, W), np.float32)
    cv2.circle(layer, (int((x0 + x1) / 2), int((y0 + y1) / 2)), 6, 1.0, -1, lineType=cv2.LINE_AA)
    layer = np.clip(cv2.GaussianBlur(layer, (0, 0), 4) * math.sin(u * math.pi) * 1.4, 0, 1)
    return _blend(frame, layer, (0.3, 1.0, 0.45))

_ZZ = None
def zzz(frame, pr, t):
    """잠: 머리 위에서 z 두 개가 떠오르며 사라짐 (2초 주기). pr = 머리 위 작은 상자"""
    global _ZZ
    if _ZZ is None:
        from PIL import ImageFont, ImageDraw
        f = ImageFont.truetype(_font(), 40); im = Image.new("L", (56, 56), 0); ImageDraw.Draw(im).text((6, 0), "z", font=f, fill=255)
        _ZZ = np.asarray(im, np.float32) / 255
    ax, ay = (pr[0] + pr[2]) / 2, pr[1]
    out = frame
    for k in range(2):
        u = ((t / 2.0) + k * 0.5) % 1.0
        z = cv2.resize(_ZZ, None, fx=0.7 + 0.5 * u, fy=0.7 + 0.5 * u); h, w = z.shape
        x = int(ax + 22 * k + 18 * math.sin(u * 6.28)); y = int(ay - 100 * u - 28 * k)
        if x < 0 or y < 0 or x + w > W or y + h > H: continue
        a = z * (math.sin(u * math.pi) * 0.9)
        out = out.copy(); out[y:y + h, x:x + w] = out[y:y + h, x:x + w] * (1 - a[..., None]) + np.array([0.9, 0.95, 1.0], np.float32) * a[..., None]
    return out

def _font():
    for d in [os.path.join(HERE, "..", "fonts"), "/usr/share/fonts/opentype/inter", r"C:\Windows\Fonts"]:
        p = os.path.join(d, "Inter-ExtraBold.otf")
        if os.path.exists(p): return p
    return "arial.ttf"

def headlight(frame, pr, amount):
    """전조등 빛 번짐(고정). pr = 전조등 두 개를 감싸는 상자"""
    if amount <= 0: return frame
    x0, y0, x1, y1 = pr
    layer = np.zeros((H, W), np.float32)
    for fx in (x0 + (x1 - x0) * 0.2, x0 + (x1 - x0) * 0.8):
        cv2.circle(layer, (int(fx), int((y0 + y1) / 2)), 9, 1.0, -1, lineType=cv2.LINE_AA)
    layer = np.clip(cv2.GaussianBlur(layer, (0, 0), 18) * amount * 2.2, 0, 0.6)
    return _blend(frame, layer, (1.0, 0.95, 0.8))

def sunrise(frame, u):
    """아침: 1초 동안 밝기·따뜻함이 오름"""
    if u >= 1: return frame
    k = ease(u); warm = np.array([1.0, 0.97, 0.9], np.float32)
    return np.clip(frame * (0.82 + 0.18 * k) * (warm * (1 - k) + 1.0 * k)[None, None, :], 0, 1)

# ---------------------------------------------------------------- 1030-01 추가 효과
_frng = np.random.default_rng(1030)
_fnoise = _frng.random(4096)
def flicker(frame, pr, t):
    """진짜 촛불: 호박 안쪽 빛이 불규칙하게 흔들림 (밝기만, 그림 왜곡 없음)"""
    k = int(t * 24) % len(_fnoise)
    amt = 0.18 + 0.22 * (0.5 * _fnoise[k] + 0.3 * _fnoise[(k + 7) % len(_fnoise)] + 0.2 * math.sin(t * 23))
    return glow(frame, pr, amt, np.array([1.0, 0.62, 0.2], np.float32), spread=0.8)

def pulse(frame, pr, t):
    """LED: 호박 안쪽 은은한 맥동 (2초 주기, ±8%)"""
    amt = 0.16 + 0.08 * math.sin(2 * math.pi * t / 2.0)
    return glow(frame, pr, amt, np.array([1.0, 0.7, 0.3], np.float32), spread=0.8)


# ---------------------------------------------------------------- 1110-01 추가 효과: 서리 번짐 전환 (그림을 휘지 않음 — 마스크 디졸브 + 흰 얼음 입자)
_qrng = np.random.default_rng(1110)
_edge_noise = cv2.GaussianBlur(_qrng.random((IH, IW)).astype(np.float32), (0, 0), 60)
_edge_noise = (_edge_noise - _edge_noise.min()) / (_edge_noise.max() - _edge_noise.min() + 1e-6)
_ice_noise = (cv2.GaussianBlur(_qrng.random((IH, IW)).astype(np.float32), (0, 0), 1.2) > 0.56).astype(np.float32)
_ice_noise = cv2.GaussianBlur(_ice_noise, (0, 0), 1.0)
_xx = np.tile(np.arange(IW, dtype=np.float32)[None, :], (IH, 1))
def frost_dissolve(a, b, u):
    """a → b: 왼쪽에서 오른쪽으로 서리가 번지듯 바뀜 (u 0..1)"""
    if u <= 0: return a
    if u >= 1: return b
    edge = -0.35 * IW + 1.7 * IW * ease(u)
    m = np.clip((edge - _xx + (_edge_noise - 0.5) * 520) / 260.0, 0, 1)
    out = a * (1 - m[..., None]) + b * m[..., None]
    band = (m * (1 - m) * 4.0) * _ice_noise * 0.85
    return out * (1 - band[..., None]) + np.float32(0.97) * band[..., None]
# 앞유리 모양(s3b 2K 좌표, 고무 테두리 안쪽 유리만 — 루미 귀·머리 부분은 뺌). 2026-11-10 격자로 측정
GLASS_S3B = [(566, 840), (590, 797), (700, 784), (900, 776), (1100, 772), (1245, 777), (1288, 800), (1335, 890),
             (1385, 1010), (1420, 1120), (1432, 1195), (1412, 1230), (1285, 1236), (1262, 1168), (1185, 1212),
             (1045, 1212), (968, 1160), (950, 1243), (750, 1246), (610, 1244), (575, 1225), (563, 1100), (562, 950)]
def glass_sheen(frame, M, poly, u):
    """깨끗해진 앞유리: 유리 모양 안에서만 청록빛 띠가 왼쪽→오른쪽으로 한 번 지나감 (유리 밖으로 넘지 않음)"""
    if not (0 < u < 1): return frame
    pts = np.array([(M @ np.array([x, y, 1.0]))[:2] for (x, y) in poly], np.float32)
    mask = np.zeros((H, W), np.float32)
    cv2.fillPoly(mask, [np.round(pts).astype(np.int32)], 1.0, lineType=cv2.LINE_AA)
    mask = cv2.GaussianBlur(mask, (0, 0), 1.2)
    x0, x1 = float(pts[:, 0].min()), float(pts[:, 0].max()); y0, y1 = float(pts[:, 1].min()), float(pts[:, 1].max())
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    w = x1 - x0
    pos = x0 + w * (-0.25 + 1.5 * ease(u))
    band = np.exp(-(((xx - pos) + (yy - (y0 + y1) / 2) * 0.45) / (0.11 * w)) ** 2)
    a = math.sin(math.pi * u)
    layer = mask * (0.10 * a + 0.50 * band * a)
    g = layer[..., None] * np.array([0.78, 1.0, 0.97], np.float32)[None, None, :]
    return 1 - (1 - frame) * (1 - g)

def glint(frame, x, y, u, size=46):
    """새 와이퍼 반짝임: 흰 네 갈래 별빛이 0.45초 동안 커졌다 사라짐 (빛만 덧입힘, 그림 왜곡 없음)"""
    if not (0 <= u < 1): return frame
    a = math.sin(math.pi * u)
    L = size * (0.55 + 0.45 * a)
    layer = np.zeros((H, W), np.float32)
    cx, cy = int(x), int(y)
    cv2.line(layer, (int(cx - L), cy), (int(cx + L), cy), 1.0, 2, lineType=cv2.LINE_AA)
    cv2.line(layer, (cx, int(cy - L)), (cx, int(cy + L)), 1.0, 2, lineType=cv2.LINE_AA)
    d = L * 0.38
    cv2.line(layer, (int(cx - d), int(cy - d)), (int(cx + d), int(cy + d)), 0.6, 1, lineType=cv2.LINE_AA)
    cv2.line(layer, (int(cx - d), int(cy + d)), (int(cx + d), int(cy - d)), 0.6, 1, lineType=cv2.LINE_AA)
    core = np.zeros((H, W), np.float32); cv2.circle(core, (cx, cy), max(3, int(L * 0.16)), 1.0, -1, lineType=cv2.LINE_AA)
    layer = np.clip(cv2.GaussianBlur(layer, (0, 0), 1.6) * 1.5 + cv2.GaussianBlur(core, (0, 0), L * 0.22) * 1.2, 0, 1) * a * 0.9
    return _blend(frame, layer, (1.0, 1.0, 1.0))

# ---------------------------------------------------------------- 구간 설계
# 좌표는 2K 그림(1536x2752) 기준. 화면에 보이는 띠 높이 ≈ 카메라 폭(vw) x 1.07
SEG = {}

EYE_H1 = (930, 1010, 1235, 1215)      # h1 ↔ h1_bl 차이로 측정 (2026-11-10)
EYE_S1C = (370, 915, 665, 1115)
EYE_S2C = (540, 990, 850, 1205)
EYE_S3C = (980, 1190, 1265, 1400)
WAVE_S3C = (760, 1200, 1050, 1560)    # s3c ↔ s3c2 흔드는 발만

SEG["vh"] = dict(
    dur=8.0,
    shots=[(0.0, 2.2, "h1", "room"), (2.2, 4.6, "h1b", "room"), (4.6, 5.6, "hcu", "cu"), (5.6, 8.0, "h2", "room")],
    cams={
        "room": [(0.0, 768, 1420, 1536), (3.4, 800, 1380, 1420), (5.6, 860, 1350, 1320), (8.0, 900, 1320, 1240)],
        "cu":   [(4.6, 768, 1800, 1536), (5.0, 768, 1820, 1420), (5.6, 768, 1830, 1380)],
    },
    fx={"h1": (300, 900, 1250, 1750), "h1b": (300, 900, 1250, 1750), "h2": (300, 900, 1250, 1750), "hcu": (300, 1100, 1250, 2500)},
    blinks=[("h1", "h1_bl", EYE_H1, 1.40, 1.50)],
    dissolve=dict(a="h1", b="h1b", t0=2.2, t1=3.4),   # 서리 번짐 전환
    punch=[5.6],
    shake=[(5.6, 0.25, 7.0)],
)

SEG["v1"] = dict(
    dur=10.0,
    shots=[(0.0, 1.8, "s1a", "room"), (1.8, 3.2, "s1ab", "room"), (3.2, 4.6, "s1cu_battery", "cu"),
           (4.6, 6.4, "s1b", "room"), (6.4, 10.0, "s1c", "room")],
    cams={
        "room": [(0.0, 768, 1500, 1536), (4.6, 720, 1280, 1340), (6.4, 700, 1220, 1280), (10.0, 680, 1160, 1200)],
        "cu":   [(3.2, 768, 1450, 1536), (3.6, 800, 1450, 1400), (4.6, 820, 1450, 1340)],
    },
    fx={"s1a": (780, 1250, 1020, 1500), "s1ab": (780, 1250, 1020, 1500), "s1cu_battery": (860, 1250, 1320, 1800),
        "s1b": (780, 1250, 1020, 1500), "s1c": (780, 1250, 1020, 1500)},
    blinks=[("s1c", "s1c_bl", EYE_S1C, 7.60, 7.70), ("s1c", "s1c_bl", EYE_S1C, 9.40, 9.50)],
    punch=[1.8, 4.6, 6.4],
    shake=[],
)

SEG["v2"] = dict(
    dur=10.0,
    # s2cu_gauge(게이지 인서트)는 글자 찐빠로 미사용 → s2ab 그림을 게이지 쪽으로 당겨서 인서트 대신 씀
    shots=[(0.0, 1.8, "s2a", "room"), (1.8, 3.6, "s2ab", "room"), (3.6, 4.8, "s2ab", "cu"),
           (4.8, 6.6, "s2b", "room"), (6.6, 10.0, "s2c", "room")],
    cams={
        "room": [(0.0, 768, 1450, 1536), (4.8, 760, 1380, 1380), (6.6, 750, 1360, 1340), (10.0, 740, 1330, 1280)],
        "cu":   [(3.6, 860, 1500, 980), (4.8, 880, 1520, 820)],
    },
    fx={"s2a": (950, 950, 1250, 1850), "s2ab": (950, 950, 1250, 1850), "s2b": (950, 950, 1250, 1850), "s2c": (950, 950, 1250, 1850)},
    blinks=[("s2c", "s2c_bl", EYE_S2C, 8.00, 8.10), ("s2c", "s2c_bl", EYE_S2C, 9.60, 9.70)],
    punch=[1.8, 3.6, 4.8, 6.6],
    shake=[],
)

SEG["v3"] = dict(
    dur=10.0,
    shots=[(0.0, 2.0, "s3a", "room"), (2.0, 3.4, "s3cu_wiper", "cu"), (3.4, 5.6, "s3b", "room"), (5.6, 10.0, "s3c", "room")],
    cams={
        "room": [(0.0, 768, 1500, 1536), (3.4, 880, 1380, 1300), (5.6, 950, 1320, 1170), (10.0, 980, 1290, 1090)],
        "cu":   [(2.0, 768, 1376, 1536), (2.4, 768, 1376, 1400), (3.4, 768, 1376, 1340)],
    },
    fx={"s3a": (450, 800, 1150, 1180), "s3cu_wiper": (300, 900, 1200, 1900), "s3b": (450, 800, 1150, 1180), "s3c": (450, 800, 1150, 1180)},
    blinks=[("s3c", "s3c_bl", EYE_S3C, 7.60, 7.70)],
    wave=dict(name="s3c", alt="s3c2", start=5.6, box=WAVE_S3C, period=0.5),
    punch=[3.4, 5.6],
    shake=[],
    sheens=[(3.5, "s3b", GLASS_S3B, 0.9)],          # 깨끗해진 앞유리 — 유리 모양에 정확히 맞춘 빛 띠
    glints=[(2.35, "s3cu_wiper", (640, 1660), 44), (2.75, "s3cu_wiper", (1120, 1130), 52),   # 새 와이퍼 날 위 별빛 2번
            (3.75, "s3b", (800, 1200), 30)],                                                   # 유리 위 새 와이퍼에도 작게 1번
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
            if ph >= 0.5: src = diff_patch(src, img(wv["alt"]), wv["box"], "wave")
        for (bn, bl, box, ta, tb) in sp.get("blinks", []):
            if bn == name and ta <= t < tb: src = blink_patch(src, img(bl), box)
        ds = sp.get("dissolve")
        if ds and ds["t0"] <= t < ds["t1"]:
            src = frost_dissolve(img(ds["a"]), img(ds["b"]), (t - ds["t0"]) / (ds["t1"] - ds["t0"]))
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
        for (ts, nm) in sp.get("arrows", []):
            if nm == name: fr = arrow(fr, pr, (t - ts) / 0.4)
        for (ts, nm) in sp.get("rings", []):
            if nm == name: fr = rings(fr, pr, (t - ts) / 0.6)
        for (ts, nm) in sp.get("leds", []):
            if nm == name: fr = led(fr, pr, (t - ts) / 0.3)
        for nm in sp.get("zzzs", []):
            if nm == name: fr = zzz(fr, pr, t)
        for (nm, am) in sp.get("headlights", []):
            if nm == name: fr = headlight(fr, pr, am)
        for nm in sp.get("flickers", []):
            if nm == name: fr = flicker(fr, pr, t)
        for nm in sp.get("pulses", []):
            if nm == name: fr = pulse(fr, pr, t)
        for (ts, nm) in sp.get("sunrises", []):
            if nm == name: fr = sunrise(fr, (t - ts) / 1.0)
        for (ts, nm, (gx, gy), gs) in sp.get("glints", []):
            if nm == name:
                gp = M @ np.array([gx, gy, 1.0])
                fr = glint(fr, gp[0], gp[1], (t - ts) / 0.45, gs)
        for (ts, nm, poly, dur_s) in sp.get("sheens", []):
            if nm == name: fr = glass_sheen(fr, M, poly, (t - ts) / dur_s)
        for (ts, nm) in sp.get("sparkles", []):
            if nm == name:
                box = sp.get("sparkle_box", {}).get(nm, sp["fx"][nm])
                fr = sparkle(fr, rect_to_plate(M, box), (t - ts) / 0.6)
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

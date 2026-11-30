# 1113-01 이미지 전용 연출 (make_motion_1111.py 기반) — 추수감사절 전 냉동고 정리 3가지 — 정지 그림으로 구간 영상(VH·V1·V2·V3) 만들기
#  - 카메라: 같은 장면 그림끼리는 좌표가 같으므로, 그림이 바뀌어도 카메라 이동은 이어짐
#  - 포즈 스냅: 그림 교체는 컷 + 0.12초 살짝 확대 튐(punch) / 놀람은 흔들림(shake)
#  - 깜빡임: _bl 그림에서 '눈 부분만' 잘라 원본에 0.1초 덮음 → 배경 질감이 떨리지 않음
#  - 1030-01 효과: (왜곡 없음 — 입자·빛만) 초인종 소리 동그라미(문) / 선반 그릇·태그 반짝임 / 진짜 촛불 흔들림(밝기만) / LED 은은한 맥동 / 손 흔들기(s3c↔s3c2 diff_patch)
# 출력: 720x1280, 24fps (Flow 영상과 같은 규격). 조립 스크립트는 가운데 띠(CROP_Y=381)만 씀
# 사용법(편 폴더, Git Bash):  python make_motion_1113.py vh   → 1113-01_vh.mp4
#                              python make_motion_1113.py all  → 만들 수 있는 구간 모두
import os, sys, math, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
EP = "1113-01"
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

def tidy_sheen(frame, M, poly, u):
    """정리된 물건 위로 따뜻한 흰빛 띠가 왼쪽→오른쪽으로 한 번 지나감 (빛만 덧입힘, 그림 왜곡 없음) — 2026-11-13 '이렇게 정리됐어요' 연출"""
    if not (0 < u < 1): return frame
    pts = np.array([(M @ np.array([x, y, 1.0]))[:2] for (x, y) in poly], np.float32)
    mask = np.zeros((H, W), np.float32)
    cv2.fillPoly(mask, [np.round(pts).astype(np.int32)], 1.0, lineType=cv2.LINE_AA)
    mask = cv2.GaussianBlur(mask, (0, 0), 6)
    x0, x1 = float(pts[:, 0].min()), float(pts[:, 0].max()); y0, y1 = float(pts[:, 1].min()), float(pts[:, 1].max())
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    w = x1 - x0
    pos = x0 + w * (-0.25 + 1.5 * ease(u))
    band = np.exp(-(((xx - pos) + (yy - (y0 + y1) / 2) * 0.45) / (0.13 * w)) ** 2)
    a_ = math.sin(math.pi * u)
    layer = mask * (0.08 * a_ + 0.62 * band * a_)
    g = layer[..., None] * np.array([1.0, 0.98, 0.90], np.float32)[None, None, :]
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


# ---------------------------------------------------------------- 1113-01 추가 효과: 눈 입자 (그림 왜곡 없음 — 흰 점만 덧입힘)
_srng = np.random.default_rng(1111)
_snow = [(_srng.random(), _srng.random(), 0.5 + _srng.random(), 1.5 + 2.5 * _srng.random(), _srng.random()) for _ in range(90)]
def snow(frame, t, amount):
    if amount <= 0.01: return frame
    layer = np.zeros((H, W), np.float32)
    for (x0, y0, sp, r, ph) in _snow:
        y = ((y0 + t * 0.085 * sp) % 1.0) * H
        x = (x0 + 0.02 * math.sin(t * 1.3 + ph * 6.28)) % 1.0 * W
        cv2.circle(layer, (int(x), int(y)), int(round(r)), 0.55 + 0.45 * ph, -1, lineType=cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer, (0, 0), 0.9) * amount
    return frame * (1 - layer[..., None]) + np.float32(0.98) * layer[..., None]


def impact(frame, x, y, u, size=70):
    """두드림 충격선: 맞은 자리에서 짧은 선 7개가 바깥으로 튀어 나감 (0.22초, 그림 왜곡 없음)"""
    if not (0 <= u < 1): return frame
    k = ease_out(u); a = 1 - u ** 2
    dark = np.zeros((H, W), np.float32); lite = np.zeros((H, W), np.float32)
    for j in range(7):
        ang = math.radians(-170 + j * 34)            # 위쪽 반원으로 퍼짐
        r0 = size * (0.35 + 0.55 * k); r1 = r0 + size * (0.55 - 0.25 * k)
        p0 = (int(x + r0 * math.cos(ang)), int(y + r0 * math.sin(ang))); p1 = (int(x + r1 * math.cos(ang)), int(y + r1 * math.sin(ang)))
        cv2.line(dark, p0, p1, 1.0, 11, lineType=cv2.LINE_AA); cv2.line(lite, p0, p1, 1.0, 6, lineType=cv2.LINE_AA)
    out = _blend(frame, dark * 0.75 * a, (0.10, 0.16, 0.25))
    return _blend(out, lite * a, (1.0, 1.0, 1.0))

# ---------------------------------------------------------------- 구간 설계 (1113-01, 지표 기반 새 방법: 훅 3초 + STEP 8초x3 + 마무리 3초)
# 좌표는 2K 그림(1536x2752) 기준. 화면에 보이는 띠 높이 = 카메라 폭(vw) x 1.07
# 카메라 값은 기본값(전체 폭에서 천천히 다가감) — 그림이 모이면 실제 그림에 맞춰 고친다
SEG = {}
_D = (300, 900, 1250, 1750)           # 상자 효과를 쓰지 않음(자리만 채움)

def auto_box(base_name, alt_name, pad=60):
    """두 그림이 가장 크게 다른 덩어리(감은 눈)의 상자를 자동으로 잡음. 뚜렷한 차이가 없으면 None
    (편집본은 그림 전체가 조금씩 달라지므로, 넓게 흐린 차이 값의 최댓값 주변만 쓴다)"""
    d = np.abs(img(base_name) - img(alt_name)).mean(2)
    g = cv2.GaussianBlur(d, (0, 0), 22)
    if g.max() < 0.02: return None
    m = (g > g.max() * 0.35).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    keep = [k for k in range(1, n) if g[lab == k].max() >= g.max() * 0.55]     # 두 눈 = 강한 덩어리 1~2개
    xs0 = min(stats[k, 0] for k in keep); ys0 = min(stats[k, 1] for k in keep)
    xs1 = max(stats[k, 0] + stats[k, 2] for k in keep); ys1 = max(stats[k, 1] + stats[k, 3] for k in keep)
    return (max(0, int(xs0 - pad)), max(0, int(ys0 - pad)), min(IW, int(xs1 + pad)), min(IH, int(ys1 + pad)))

# ---------------------------------------------------------------- 표시(화살표·라벨) — 2026-11-13 추가
# 흰색 굽은 화살표(검은 테두리 + 옅은 그림자). 좌표는 원본 그림(1536x2752) 기준 → 그림에 먼저 얹은 뒤 카메라를 걸므로 어긋나지 않음
# 크기: 화면 폭의 약 1/5 (사용자 확정 '줄인 크기'): 몸통 28 / 화살촉 100 / 테두리 10 (카메라 폭 1400 기준)
_marks = {}
def _bez(p0, c, tip, n=400):
    return [((1-t)**2*p0[0]+2*(1-t)*t*c[0]+t*t*tip[0], (1-t)**2*p0[1]+2*(1-t)*t*c[1]+t*t*tip[1]) for t in (i/n for i in range(n+1))]

def make_arrow(key, p0, ctrl, tip, body=28, head=100, edge=10):
    pad = 140
    xs = [p0[0], ctrl[0], tip[0]]; ys = [p0[1], ctrl[1], tip[1]]
    x0, y0 = int(max(0, min(xs) - pad)), int(max(0, min(ys) - pad)); x1, y1 = int(min(IW, max(xs) + pad)), int(min(IH, max(ys) + pad))
    S = 3; w, h = (x1 - x0) * S, (y1 - y0) * S
    L = lambda p: ((p[0] - x0) * S, (p[1] - y0) * S)
    pts = _bez(p0, ctrl, tip)
    ang = math.atan2(tip[1] - pts[-25][1], tip[0] - pts[-25][0])
    body_pts = [p for p in pts if math.hypot(p[0] - tip[0], p[1] - tip[1]) > head * 0.72]
    def tri():
        wd = 0.52
        return [tip, (tip[0] + head * math.cos(ang + math.pi - wd), tip[1] + head * math.sin(ang + math.pi - wd)),
                (tip[0] + head * math.cos(ang + math.pi + wd), tip[1] + head * math.sin(ang + math.pi + wd))]
    def draw(col, bw, rnd):
        im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
        r = bw * S / 2
        for p in body_pts:
            x, y = L(p); d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        T = [L(p) for p in tri()]
        d.polygon(T, fill=255); d.line(T + [T[0]], fill=255, width=int(rnd * S), joint="curve")
        rr = rnd * S / 2
        for x, y in T: d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=255)
        return im.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    dark = np.asarray(draw(0, body + edge * 2, 16 + edge * 2), np.float32) / 255
    lite = np.asarray(draw(0, body, 16), np.float32) / 255
    sh = Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))
    sh = np.roll(np.roll(np.asarray(sh, np.float32) / 255, 18, 0), 13, 1) * 0.5
    _marks[key] = dict(box=(x0, y0, x1, y1), layers=[(sh, (0, 0, 0)), (dark, (0.08, 0.08, 0.08)), (lite, (1, 1, 1))])

def make_label(key, text, cx, cy, size=92):
    fp = None
    for d_ in (os.path.join(os.path.dirname(HERE), "fonts"), os.path.join(HERE, "fonts"), "/usr/share/fonts/opentype/inter"):
        if os.path.exists(os.path.join(d_, "Inter-ExtraBold.otf")): fp = os.path.join(d_, "Inter-ExtraBold.otf"); break
    f = ImageFont.truetype(fp, size)
    tw = f.getlength(text); bw, bh = int(tw + 90), int(size * 1.5)
    x0, y0 = int(cx - bw / 2 - 40), int(cy - bh / 2 - 40); x1, y1 = x0 + bw + 80, y0 + bh + 80
    S = 3
    pill = Image.new("L", ((x1 - x0) * S, (y1 - y0) * S), 0)
    ImageDraw.Draw(pill).rounded_rectangle([40 * S, 40 * S, (40 + bw) * S, (40 + bh) * S], radius=bh * S // 2, fill=255)
    edge = pill.filter(ImageFilter.MaxFilter(2 * 8 * S // 2 * 2 + 1)).resize((x1 - x0, y1 - y0), Image.LANCZOS)
    pill = pill.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    txt = Image.new("L", (x1 - x0, y1 - y0), 0)
    bb = f.getbbox(text)
    ImageDraw.Draw(txt).text((40 + (bw - (bb[2] - bb[0])) / 2 - bb[0], 40 + (bh - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=255)
    A = lambda im: np.asarray(im, np.float32) / 255
    sh = np.roll(np.roll(A(edge.filter(ImageFilter.GaussianBlur(16))), 18, 0), 13, 1) * 0.5
    _marks[key] = dict(box=(x0, y0, x1, y1), layers=[(sh, (0, 0, 0)), (A(edge), (0.08, 0.08, 0.08)), (A(pill), (1.0, 0.84, 0.0)), (A(txt), (0.0, 0.0, 0.0))])

def apply_mark(src, key, a):
    if a <= 0: return src
    m = _marks[key]; x0, y0, x1, y1 = m["box"]
    out = src.copy(); reg = out[y0:y1, x0:x1]
    for layer, col in m["layers"]:
        al = (layer * a)[..., None]
        reg = reg * (1 - al) + np.asarray(col, np.float32)[None, None, :] * al
    out[y0:y1, x0:x1] = reg
    return out

# 화살표 좌표(원본 그림 기준, 채택한 그림을 격자로 보고 정함 — 2026-11-13)
make_arrow("a_s1a", (1000, 1010), (850, 1090), (852, 1305))     # 루미가 꺼내는 파란 상자 윗부분
make_arrow("a_s1c", (570, 1170), (545, 1350), (672, 1425))      # 선반 앞에 놓는 성에 낀 봉지
make_arrow("a_s2b", (545, 1320), (565, 1560), (775, 1640))      # 두 발로 누르는 지퍼백
make_arrow("a_s3c", (905, 870), (745, 1010), (792, 1195))       # 돌리는 온도 다이얼
make_label("l_s3c", "0\u00b0F", 1300, 800)                      # 문 안쪽 빈 면(온도계 위)

SEG["vh"] = dict(
    dur=3.0,
    shots=[(0.0, 1.5, "hcu", "room"), (1.5, 1.9, "hcub", "room"), (1.9, 2.3, "hcu", "room"), (2.3, 3.0, "hcub", "room")],
    cams={"room": [(0.0, 790, 1440, 1536), (0.45, 820, 1440, 1420), (3.0, 830, 1440, 1370)]},
    fx={"hcu": _D, "hcub": _D},
    blinks=[],
    punch=[1.5, 2.3],
    shake=[(0.0, 0.35, 9.0), (1.5, 0.2, 5.0), (2.3, 0.2, 5.0)],
)

SEG["v1"] = dict(
    dur=8.0,
    shots=[(0.0, 2.0, "s1a", "room"), (2.0, 5.75, "s1b", "room"), (5.75, 8.0, "s1c", "room")],
    cams={"room": [(0.0, 768, 1450, 1536), (2.0, 790, 1440, 1420), (5.75, 800, 1420, 1320), (8.0, 800, 1410, 1280)]},
    fx={"s1a": _D, "s1b": _D, "s1c": _D},
    blinks=[("s1c", "s1c_bl", None, 7.35, 7.45)],
    marks=[("s1a", 0.45, 1.95, "a_s1a"), ("s1c", 5.95, 7.95, "a_s1c")],
    punch=[2.0, 5.75],
    shake=[],
)

SEG["v2"] = dict(
    dur=8.0,
    shots=[(0.0, 2.7, "s2a", "room"), (2.7, 5.1, "s2b", "room"), (5.1, 8.0, "s2c", "room")],
    cams={"room": [(0.0, 886, 1345, 1300), (2.7, 880, 1365, 1260), (5.1, 870, 1380, 1190), (8.0, 870, 1380, 1150)]},   # STEP 표시가 루미 귀를 가리지 않게 위쪽 여백
    fx={"s2a": _D, "s2b": _D, "s2c": _D},
    blinks=[("s2c", "s2c_bl", None, 7.30, 7.40)],
    marks=[("s2b", 2.95, 5.05, "a_s2b")],
    # 정리된 봉지 3개: 흰빛이 한 번 훑고, 봉지마다 반짝임이 차례로
    tidy=[(5.3, "s2c", [(575, 1455), (1190, 1455), (1145, 1770), (605, 1770)], 1.0)],
    glints=[(5.55, "s2c", (700, 1490), 68), (5.8, "s2c", (860, 1480), 68), (6.05, "s2c", (1050, 1490), 68),
            (6.9, "s2c", (760, 1640), 54), (7.15, "s2c", (1000, 1630), 54)],
    punch=[2.7, 5.1],
    shake=[],
)

SEG["v3"] = dict(
    dur=11.0,                           # 0~8초 STEP 3, 8~11초 마무리(e1)
    shots=[(0.0, 1.95, "s3a", "room"), (1.95, 4.85, "s3b", "room"), (4.85, 8.0, "s3c", "dial"), (8.0, 11.0, "e1", "end")],
    cams={
        "room": [(0.0, 790, 1500, 1536), (1.95, 800, 1490, 1440), (4.85, 800, 1480, 1380)],
        "dial": [(4.85, 830, 1320, 1400), (8.0, 880, 1280, 1220)],
        "end":  [(8.0, 820, 1540, 1420), (11.0, 840, 1590, 1220)],
    },
    fx={"s3a": _D, "s3b": _D, "s3c": _D, "e1": _D},
    blinks=[("s3c", "s3c_bl", None, 7.45, 7.55)],
    marks=[("s3c", 5.05, 6.6, "a_s3c"), ("s3c", 6.35, 8.0, "l_s3c")],
    # 정리된 냉동고 안: 흰빛이 한 번 훑고, 칸마다 반짝임이 위에서 아래로
    tidy=[(2.2, "s3b", [(305, 965), (842, 965), (842, 1955), (305, 1955)], 1.1)],
    glints=[(2.45, "s3b", (415, 1090), 68), (2.7, "s3b", (735, 1085), 68), (2.95, "s3b", (420, 1395), 68),
            (3.2, "s3b", (715, 1575), 68), (3.45, "s3b", (400, 1835), 68), (3.7, "s3b", (720, 1845), 68)],
    punch=[1.95, 4.85, 8.0],
    shake=[(0.0, 0.25, 5.0)],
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
            if bn == name and ta <= t < tb:
                bx = box or auto_box(bn, bl)
                if bx: src = blink_patch(src, img(bl), bx)
        ds = sp.get("dissolve")
        if ds and ds["t0"] <= t < ds["t1"]:
            src = frost_dissolve(img(ds["a"]), img(ds["b"]), (t - ds["t0"]) / (ds["t1"] - ds["t0"]))
        for (mn, ta, tb, mk) in sp.get("marks", []):          # 화살표·라벨: 원본 그림에 얹음(0.15초 나타남/사라짐)
            if mn == name and ta <= t < tb:
                src = apply_mark(src, mk, ease((t - ta) / 0.15) * (1 - ease((t - (tb - 0.15)) / 0.15)))
        cx, cy, vw = cam_at(sp["cams"][camkey], t)
        for tp in sp.get("punch", []):              # 도착 순간 살짝 확대 튐
            if 0 <= t - tp < 0.12: vw /= 1 + 0.035 * (1 - (t - tp) / 0.12)
        dx = dy = 0.0
        for (ts, d, a) in sp.get("shake", []):
            if 0 <= t - ts < d:
                k = 1 - (t - ts) / d
                dx += a * k * math.sin((t - ts) * 95); dy += a * 0.6 * k * math.cos((t - ts) * 77)
        for th in sp.get("hits", []):                # 두드림: 0.16초 동안 아래로 쿵(감쇠) + 확대 튐
            if 0 <= t - th < 0.16:
                k = 1 - (t - th) / 0.16
                dy += 16 * k * math.cos((t - th) * 60); vw /= 1 + 0.05 * k
        fr, M = warp(src, cx, cy, vw, dx, dy)
        if name == "s3b":
            for th in sp.get("hits", []):
                hp = M @ np.array([sp["hit_pt"][0], sp["hit_pt"][1], 1.0])
                fr = impact(fr, hp[0], hp[1], (t - th) / 0.22, size=70 * (W / vw) * 1.3)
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
        for (ts, nm, poly, dur_s) in sp.get("tidy", []):
            if nm == name: fr = tidy_sheen(fr, M, poly, (t - ts) / dur_s)
        for (ts, nm, poly, dur_s) in sp.get("sheens", []):
            if nm == name: fr = glass_sheen(fr, M, poly, (t - ts) / dur_s)
        for (nm, ts, am) in sp.get("snow", []):
            if nm == name and t >= ts: fr = snow(fr, t, am * ease((t - ts) / 0.6) if ts > 0 else am)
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

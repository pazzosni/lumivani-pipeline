# 1026-01 VH (훅) 합성 v2 — 정지 그림 3장으로 '걸어오는' 움직임 만들기
#  ① 먼 끝 k1  ② 가운데 k1  ③ 놀란 k2
#  두 k1은 배경이 픽셀 단위로 같음 → 차이로 루미만 오려내고, 배경은 고정한 채
#  가운데 루미를 작게 줄여 먼 끝에 놓고 걸음 흔들림을 섞어 가운데까지 걸어오게 함
# 출력: 720x1280, 24fps, 8초 (Omni 원본과 같은 규격)
# 사용법(편 폴더, Git Bash): python make_vh_1026.py  → 1026-01_vh.mp4
import subprocess, sys
import numpy as np
import cv2
from PIL import Image

import os
HERE = os.path.dirname(os.path.abspath(__file__))
EP = "1026-01"
# 편 폴더에 이 이름으로 두면 됨 (1K·2K 상관없음 — 읽을 때 768x1376으로 맞춤)
NAMES = {
    "FAR": [f"{EP}_k1.png"],                          # 횡단보도 먼 끝에서 걸어오기 시작하는 루미 (14:46 채택본)
    "MID": [f"{EP}_k1_mid.png", f"{EP}_k1mid.png"],   # 횡단보도 가운데, 평온한 루미, 불빛 없음 (13:20 채택본)
    "K2":  [f"{EP}_k2.png"],                          # 불빛 + 놀란 루미 (13:23 채택본)
}
def find(key):
    for n in NAMES[key]:
        for d in (HERE, os.getcwd()):
            p = os.path.join(d, n)
            if os.path.exists(p): return p
    return None
paths = {k: find(k) for k in NAMES}
print("=== 그림 위치 점검 ===")
for k, v in paths.items(): print(f"  {'OK ' if v else '없음'} {k:<4} {v or ' / '.join(NAMES[k])}")
if not all(paths.values()):
    print("[중단] 위 그림을 편 폴더에 그 이름으로 넣어 주세요."); sys.exit(1)
FAR, MID, K2 = paths["FAR"], paths["MID"], paths["K2"]
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, f"{EP}_vh.mp4")
DEBUG = len(sys.argv) > 2

def rd(p):
    im = Image.open(p).convert("RGB")
    if im.size != (768, 1376):          # 좌표 값이 768x1376 기준 → 2K 다운로드도 같은 크기로 맞춤
        im = im.resize((768, 1376), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255.0

far, mid, k2 = rd(FAR), rd(MID), rd(K2)
SH, SW = far.shape[:2]                       # 1376 x 768

# ---------- 먼 끝 루미 영역 → 행 단위 보간으로 지워 깨끗한 배경 만들기 ----------
d_fm = np.abs(far - mid).max(2)
fx0, fx1, fy0, fy1 = 320, 465, 425, 660      # 먼 끝 루미가 있는 상자(그림 확인 값)
far_mask = np.zeros((SH, SW), np.uint8)
sub = (d_fm[fy0:fy1, fx0:fx1] > 0.12).astype(np.uint8)
far_mask[fy0:fy1, fx0:fx1] = sub
far_mask = cv2.dilate(far_mask, np.ones((9, 9), np.uint8))
clean = far.copy()
for y in range(fy0 - 6, fy1 + 6):
    row = far_mask[y]
    xs = np.nonzero(row)[0]
    if len(xs) == 0:
        continue
    l, r = max(xs.min() - 1, 0), min(xs.max() + 1, SW - 1)
    t = np.linspace(0, 1, r - l + 1)[:, None]
    clean[y, l:r + 1] = clean[y, l] * (1 - t) + clean[y, r] * t
clean = clean.copy()
# 보간 경계를 살짝 흐려 티 안 나게
blur = cv2.GaussianBlur(clean, (0, 0), 2.0)
m3 = cv2.GaussianBlur(far_mask.astype(np.float32), (0, 0), 3.0)[..., None]
clean = clean * (1 - m3) + blur * m3

# ---------- 가운데 루미 오려내기 ----------
d_mc = np.abs(mid - clean).max(2)
mmask = (d_mc > 0.07).astype(np.uint8)
mmask[:400] = 0; mmask[905:] = 0; mmask[:, :255] = 0; mmask[:, 545:] = 0   # 루미 주변만(옆으로 번진 그림자 차이 제외)
mmask = cv2.morphologyEx(mmask, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
n, lab, stats, _ = cv2.connectedComponentsWithStats(mmask)
big = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
mmask = (lab == big).astype(np.uint8)
mmask = cv2.morphologyEx(mmask, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
# 구멍 메우기
ff = mmask.copy(); h_, w_ = ff.shape
cv2.floodFill(ff, np.zeros((h_ + 2, w_ + 2), np.uint8), (0, 0), 1)
mmask = mmask | (1 - ff)
# 발밑 줄무늬·그림자는 빼고 발만 남김 (그림 확인 값: 발 바닥 y≈887)
band = mmask[848:].copy(); mmask[848:] = 0
paws = np.zeros_like(mmask)
cv2.ellipse(paws, (362, 870), (22, 18), 0, 0, 360, 1, -1)
cv2.ellipse(paws, (410, 858), (17, 12), 0, 0, 360, 1, -1)
mmask = mmask | (paws & 1)
alpha = cv2.GaussianBlur(mmask.astype(np.float32), (0, 0), 1.5)
ys, xs = np.nonzero(mmask)
mx0, mx1, my0, my1 = xs.min(), xs.max(), ys.min(), ys.max()
sprite = mid[my0:my1 + 1, mx0:mx1 + 1].copy()
salpha = alpha[my0:my1 + 1, mx0:mx1 + 1].copy()
mid_feet = (385.0, 887.0)                    # 발 기준점(가운데 루미 발바닥)
my1_feet = 887
mid_h = 887 - my0
fys, fxs = np.nonzero(far_mask[fy0:fy1, fx0:fx1])
far_h = 640 - 441                              # 먼 끝 루미 귀~발바닥(그림 확인 값)
far_feet = (390.0, 640.0)
S0 = far_h / mid_h
print("mid box", mx0, mx1, my0, my1, "far_h", far_h, "S0", round(S0, 3), "far_feet", far_feet, "mid_feet", mid_feet)
if DEBUG:
    Image.fromarray((clean * 255).astype(np.uint8)).save("dbg_clean.png")
    Image.fromarray((alpha * 255).astype(np.uint8)).save("dbg_alpha.png")

def place(bg, s, feet, rot_deg, bob):
    """sprite를 배율 s, 발 위치 feet에 회전·통통 튀김을 주어 합성"""
    sw, sh = sprite.shape[1], sprite.shape[0]
    nw, nh = max(2, int(round(sw * s))), max(2, int(round(sh * s)))
    sp = cv2.resize(sprite, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    al = cv2.resize(salpha, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    if abs(rot_deg) > 0.01:
        M = cv2.getRotationMatrix2D((nw / 2, nh), rot_deg, 1.0)   # 발 중심 회전
        sp = cv2.warpAffine(sp, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        al = cv2.warpAffine(al, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    fx_off = (mid_feet[0] - mx0) * s; fy_off = (887 - my0) * s
    x0 = int(round(feet[0] - fx_off)); y0 = int(round(feet[1] - fy_off - bob))
    out = bg.copy()
    sh = np.zeros((SH, SW), np.float32)
    cv2.ellipse(sh, (int(feet[0]), int(feet[1] - 2)), (max(2, int(70 * s)), max(2, int(12 * s))), 0, 0, 360, 1.0, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 6 * s + 1)[..., None]
    out = out * (1 - 0.45 * sh)
    X0, Y0 = max(x0, 0), max(y0, 0); X1, Y1 = min(x0 + nw, SW), min(y0 + nh, SH)
    if X1 <= X0 or Y1 <= Y0:
        return out
    a = al[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None]
    out[Y0:Y1, X0:X1] = out[Y0:Y1, X0:X1] * (1 - a) + sp[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * a
    return out

# ---------- 빛 ----------
W, H, FPS, DUR = 720, 1280, 24, 8.0
N = int(FPS * DUR)
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
LY = 0.445 * SH
core = np.exp(-(((xx + 0.05 * SW) / (0.42 * SW)) ** 2 + ((yy - LY) / (0.06 * SH)) ** 2))
halo = np.exp(-(((xx + 0.05 * SW) / (0.95 * SW)) ** 1.6 + ((yy - LY) / (0.22 * SH)) ** 2))
spots = sum(np.exp(-(((xx - sx) / 24.0) ** 2 + ((yy - LY - dy) / 15.0) ** 2)) for sx, dy in [(8, -6), (84, 4)])
beam = np.clip(core * 0.55 + halo * 0.45 + spots, 0, 1.2)[..., None]
warm = np.array([1.0, 0.97, 0.90], np.float32)

def screen(base, k):
    l = np.clip(beam * k, 0, 1) * warm
    return 1 - (1 - base) * (1 - l)

def smooth(t, a, b):
    if t <= a: return 0.0
    if t >= b: return 1.0
    x = (t - a) / (b - a); return x * x * (3 - 2 * x)

def to_out(img, s, cy=0.52):
    """카메라 푸시인 + 720x1280으로"""
    h, w = img.shape[:2]
    cw, ch = w / s, (w / s) * H / W
    x0 = (w - cw) / 2; y0 = min(max(cy * h - ch / 2, 0), h - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if s < 1.1 else cv2.INTER_LINEAR)

# 타임라인
T_WALK0, T_WALK1 = 0.3, 2.7     # 먼 끝 → 가운데 걸어옴
T_GLOW0 = 0.8
T_FLASH, T_FLASH_END = 3.4, 4.0
FLASH_MAX = 0.7
STEP_HZ = 2.2                   # 초당 걸음 수

proc = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
     "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
     "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)

for i in range(N):
    t = i / FPS
    cam = 1.0 + 0.06 * (t / DUR)
    if t < T_FLASH:
        if t <= T_WALK0:
            fr = far
        elif t >= T_WALK1:
            fr = mid
        else:
            u = (t - T_WALK0) / (T_WALK1 - T_WALK0)
            p = u * u * (3 - 2 * u) * 0.25 + u * 0.75          # 거의 일정한 걸음, 끝만 부드럽게
            s = S0 + (1 - S0) * p
            fx = far_feet[0] + (mid_feet[0] - far_feet[0]) * p
            fyv = far_feet[1] + (mid_feet[1] - far_feet[1]) * p
            ph = (t - T_WALK0) * STEP_HZ * np.pi
            env = np.sin(np.pi * min(u * 1.2, 1.0)) if u < 0.85 else np.sin(np.pi * 0.85 * 1.2) * (1 - (u - 0.85) / 0.15)
            env = max(env, 0)
            bob = abs(np.sin(ph)) * 0.035 * mid_h * s * env
            rot = 2.2 * np.sin(ph) * env
            fr = place(clean, s, (fx, fyv), rot, bob)
        g = 0.25 * smooth(t, T_GLOW0, T_WALK1) + 0.85 * smooth(t, 1.6, T_FLASH) ** 1.3
        fr = screen(fr, g)
        f = smooth(t, T_FLASH - 0.3, T_FLASH)
    else:
        fr = k2
        f = 1 - smooth(t, T_FLASH, T_FLASH_END)
    out = to_out(fr, cam + (0.012 * np.sin((t - T_FLASH) * 60) if T_FLASH <= t < T_FLASH + 0.25 else 0))
    out = out * (1 - FLASH_MAX * f) + FLASH_MAX * f
    proc.stdin.write((np.clip(out, 0, 1) * 255).astype(np.uint8).tobytes())

proc.stdin.close(); proc.wait()
print("done", OUT)

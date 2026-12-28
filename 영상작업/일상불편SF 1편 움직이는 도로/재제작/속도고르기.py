# -*- coding: utf-8 -*-
"""한 방향으로 움직이는 큰 물체(차)가 프레임마다 조금씩 덜컥거릴 때 속도를 고르게 편다. 프레임을 섞거나 복제하지 않는다.
python 속도고르기.py 입력.mp4 출력.mp4 시작프레임 끝프레임   (그 구간 밖은 그대로)
원리: 프레임마다 물체가 간 거리를 재서 부드러운 곡선에 맞추고, 모자라거나 넘친 만큼만 그 프레임 한 장을 움직임 방향으로 밀어 준다."""
import sys, subprocess, cv2, numpy as np
from scipy.ndimage import gaussian_filter1d
src, dst, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
c = cv2.VideoCapture(src); c.set(cv2.CAP_PROP_POS_FRAMES, a); F = [c.read()[1] for _ in range(b - a + 1)]
H, W = F[0].shape[:2]; G = [cv2.resize(cv2.cvtColor(f, 6), (W // 2, H // 2), interpolation=cv2.INTER_AREA) for f in F]
D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flow(i, j): return D.calc(G[i], G[j], None)
def speed(f):
    x = f[int(H * .13):int(H * .36), :, 0][::4, ::4].ravel(); hi = np.percentile(x, 92)
    return float(np.median(x[x > .5 * hi])) if hi > 1 else max(hi, 0.0)
FW = [flow(i, i + 1) for i in range(len(F) - 1)]; v = np.array([speed(f) for f in FW])
def pulse(v): s = gaussian_filter1d(v, 3); m = s > 4; return float(np.mean(np.abs(v - s)[m] / s[m]))
s = gaussian_filter1d(v, 3.0); r = np.concatenate([[0], np.cumsum(s) - np.cumsum(v)])                # 있어야 할 자리 - 지금 자리
r -= np.linspace(r[0], r[-1], len(r)); print("속도", v.round(1).tolist()); print("밀 거리", r.round(1).tolist())
gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); O = []
for i, f in enumerate(F):
    if i in (0, len(F) - 1) or abs(r[i]) < .15: O.append(f); continue
    fl = FW[i] if i < len(FW) else -flow(i, i - 1); bk = flow(i, i - 1); fl = (fl - bk) / 2                 # 앞뒤 평균 움직임
    sp = max(speed(fl), 1.0); k = float(np.clip(r[i] / sp, -.6, .6)); d = cv2.resize(cv2.GaussianBlur(fl, (0, 0), 2), (W, H)) * 2 * k
    m = np.clip((np.abs(d[..., 0]) / (abs(k) * sp * 2) - .25) * 3, 0, 1)[..., None]; d = d * m                 # 멈춘 배경은 건드리지 않는다
    p = np.dstack([gx, gy]) - d; O.append(cv2.remap(f, p[..., 0], p[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE))
g2 = [cv2.resize(cv2.cvtColor(f, 6), (W // 2, H // 2), interpolation=cv2.INTER_AREA) for f in O]
v2 = np.array([speed(D.calc(g2[i], g2[i + 1], None)) for i in range(len(O) - 1)]); print("고친 뒤", v2.round(1).tolist())
print("들쭉날쭉 %.3f -> %.3f" % (pulse(v), pulse(v2)))
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
    "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", "-bf", "0", dst], stdin=subprocess.PIPE)
c.set(cv2.CAP_PROP_POS_FRAMES, 0); n = 0
while True:
    ok, f = c.read()
    if not ok: break
    p.stdin.write((O[n - a] if a <= n <= b else f)[..., ::-1].tobytes()); n += 1
p.stdin.close(); p.wait(); print(n, "장")

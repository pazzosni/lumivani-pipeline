# -*- coding: utf-8 -*-
"""천천히 따라 움직이는 카메라를 첫 장 기준으로 고정한다. python 카메라고정.py 입력.mp4 출력.mp4 "x0,y0,x1,y1;..."(첫 장에서 사람이나 차가 움직이는 곳들, 맞춤 계산에서 뺌) [프레임수]
배경 점을 첫 장과 맞춰 원근 변환을 구하고, 깊이 차이로 남는 어긋남은 구역별로 편 다음 시간 방향으로 고르게 하고, 드러난 가장자리만 첫 장의 배경으로 채운다. 프레임 섞기·복제 없음"""
import cv2, sys, numpy as np, subprocess
def g1(v, s, axis=0, mode=None):
    r = int(4 * s + .5); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); x = np.pad(v, ((r, r), (0, 0)), mode='edge'); return np.stack([np.convolve(x[:, j], k, 'valid') for j in range(v.shape[1])], 1)
src, dst = sys.argv[1:3]; BX = [list(map(int, b.split(","))) for b in sys.argv[3].split(";")]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 999
c = cv2.VideoCapture(src); F = []
while len(F) < N:
    o, f = c.read()
    if not o: break
    F.append(f)
H, W = F[0].shape[:2]; m = np.full((H, W), 255, np.uint8); 
for bx in BX: m[bx[1]:bx[3], bx[0]:bx[2]] = 0
m[:, :3] = 0; m[:, -3:] = 0
G = [cv2.cvtColor(f, 6) for f in F]; P0 = cv2.goodFeaturesToTrack(G[0], 1500, .004, 7, mask=m); P = P0.copy(); ok = np.ones(len(P0), bool)
C0 = np.float32([[0, 0], [W, 0], [W, H], [0, H]]).reshape(-1, 1, 2); Q = [C0.reshape(-1)]
GX, GY = np.meshgrid(np.linspace(0, W, 25), np.linspace(0, H, 43)); R = [np.zeros((43, 25, 2), np.float32)]
def mesh(p, r):
    d2 = (GX[..., None] - p[:, 0]) ** 2 + (GY[..., None] - p[:, 1]) ** 2; w = np.exp(-d2 / (2 * 38 ** 2)) + 1e-3 * np.exp(-d2 / (2 * 130 ** 2)) + 1e-9; return (w @ r / w.sum(-1, keepdims=True)).astype(np.float32)
for i in range(1, len(F)):
    n, s, _ = cv2.calcOpticalFlowPyrLK(G[i - 1], G[i], P, None, winSize=(21, 21), maxLevel=3); b, s2, _ = cv2.calcOpticalFlowPyrLK(G[i], G[i - 1], n, None, winSize=(21, 21), maxLevel=3)
    ok &= (s.ravel() > 0) & (np.abs(b - P).max((1, 2)) < 1); P = n
    A, inl = cv2.findHomography(P0[ok], P[ok], cv2.RANSAC, 2.0); Q.append(cv2.perspectiveTransform(C0, A).reshape(-1))
    a, z = P0[ok][:, 0], (P[ok] - cv2.perspectiveTransform(P0[ok], A))[:, 0]; d2 = ((a[:, None] - a[None]) ** 2).sum(-1); nb = np.argsort(d2, 1)[:, :12]; u = np.linalg.norm(z - np.median(z[nb], 1), axis=1) < 1.5; R.append(mesh(a[u], z[u]))
    if i % 20 == 0: e = np.linalg.norm(cv2.perspectiveTransform(P0[ok], A) - P[ok], axis=2).ravel(); print(i, "점", ok.sum(), "맞은 점", int(inl.sum()), "어긋남 가운데값 %.2f 90%% %.2f px" % (np.median(e), np.percentile(e, 90)), "모서리 이동", np.round(Q[-1] - Q[0]).astype(int).tolist(), flush=True)
Q = np.array(Q); S = g1(Q, 1.5, axis=0, mode="nearest"); S[0] = Q[0]; R = np.array(R); R = g1(R.reshape(len(R), -1), 2.0).reshape(R.shape)
XY = np.stack(np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)), -1)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
for i, f in enumerate(F):
    A = cv2.getPerspectiveTransform(C0, S[i].astype(np.float32).reshape(-1, 1, 2)); mp = cv2.perspectiveTransform(XY.reshape(-1, 1, 2), A).reshape(H, W, 2) + cv2.resize(R[i], (W, H), interpolation=cv2.INTER_CUBIC); mp = mp.astype(np.float32)
    w = cv2.remap(f, mp[..., 0], mp[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); k = np.zeros((H, W), np.uint8); k[6:-6, 6:-6] = 255
    k = cv2.remap(k, mp[..., 0], mp[..., 1], cv2.INTER_LINEAR)
    if i: k = cv2.copyMakeBorder(k, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0); k = np.clip(cv2.distanceTransform((k > 127).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1] / 14, 0, 1)[..., None]; w = np.where(k >= 1, w, w * k + F[0] * (1 - k)).astype(np.uint8)
    p.stdin.write((F[0] if i == 0 else w).tobytes())
p.stdin.close(); p.wait()

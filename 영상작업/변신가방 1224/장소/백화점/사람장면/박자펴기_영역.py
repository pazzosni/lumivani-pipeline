# -*- coding: utf-8 -*-
"""(재제작\\박자펴기.py의 사본. 화면 전체 대신 여섯째 인자 "x0,y0,x1,y1" 안의 움직임으로 박자를 잰다)
Wan 영상은 프레임을 복제하지 않아도 움직임이 '조금, 많이, 조금, 많이' 하고 나와 덜컥거린다. 그 박자를 고르게 편다.
python 박자펴기.py 입력.mp4 출력.mp4 "0,81,162,..,688" [흔들림을 나중에 넣은 컷 번호 "3,4"] [건너뛸 컷 "7"]
원리: 광학 흐름으로 프레임 사이 진짜 이동량을 재서 고른 시간표를 만들고, 어긋난 만큼(한 걸음의 절반 이하) 그 프레임 한 장만 움직임을 따라 민다. 섞기·복제 없음."""
import sys, subprocess, cv2, numpy as np
from scipy.ndimage import gaussian_filter1d as g1
src, dst = sys.argv[1:3]; C = list(map(int, sys.argv[3].split(",")))
SH = set(map(int, filter(None, (sys.argv[4] if len(sys.argv) > 4 else "").split(",")))); SK = set(map(int, filter(None, (sys.argv[5] if len(sys.argv) > 5 else "").split(","))))
D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); cap = cv2.VideoCapture(src)
H, W = int(cap.get(4)), int(cap.get(3)); w, h = W // 2, H // 2
gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
gray = lambda f: cv2.resize(cv2.cvtColor(f, 6), (w, h), interpolation=cv2.INTER_AREA)
def flow(a, b, shake):
    f = D.calc(a, b, None); return f - np.median(f.reshape(-1, 2), 0) if shake else f
RX = list(map(int, sys.argv[6].split(",")))   # 움직이는 것이 있는 네모(원본 px)
def step(f): m = np.linalg.norm(f, axis=2)[RX[1]//2:RX[3]//2:3, RX[0]//2:RX[2]//2:3].ravel(); return float(np.sort(m)[-len(m) // 6:].mean())
def norm(v): e = g1(v, 3.0); return np.where(e > .25, v / np.maximum(e, .25), 1.0), e
def pulse(v): n, e = norm(v); q = e > .25; return float(np.abs(n - 1)[q].mean()) if q.any() else 0.0
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
    "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", "-bf", "0", dst], stdin=subprocess.PIPE)
def KEEP(u):   # 거의 멈춘 곳(배경)은 밀지 않아 원본 화소를 그대로 쓴다
    x = np.clip((np.linalg.norm(cv2.GaussianBlur(u, (0, 0), 3), axis=2) - .12) / .35, 0, 1); return cv2.resize(x * x * (3 - 2 * x), (W, H))[..., None]
def carbg(F, O, DD):   # 일곱째 인자 "차": 차가 빠져나간 끝 장면을 배경판으로 맞춰, 민 것은 차만 남기고 울타리·길은 원본으로 돌린다
    L = F[-1]; g = cv2.cvtColor(L, 6); P = cv2.goodFeaturesToTrack(g, 2500, .004, 6); q = P.copy(); ok = np.ones(len(P), bool); A = [None] * len(F); A[-1] = np.eye(3); pr = g
    for i in range(len(F) - 2, -1, -1):
        c_ = cv2.cvtColor(F[i], 6); n, s, _ = cv2.calcOpticalFlowPyrLK(pr, c_, q, None, winSize=(21, 21), maxLevel=3); b, _, _ = cv2.calcOpticalFlowPyrLK(c_, pr, n, None, winSize=(21, 21), maxLevel=3); ok &= (s.ravel() > 0) & (np.abs(b - q).max((1, 2)) < .7); q = n; pr = c_
        A[i] = cv2.findHomography(P[ok], q[ok], cv2.RANSAC, 1.5)[0] if ok.sum() > 30 else A[i + 1]
    R = []
    for i, f in enumerate(F):
        pl = cv2.warpPerspective(L, A[i], (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); e = cv2.GaussianBlur(np.abs(f.astype(np.float32) - pl).max(2), (0, 0), 2.5)
        m = cv2.morphologyEx((e > 16).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); n_, lb, st, _ = cv2.connectedComponentsWithStats(m); m = (lb == 1 + np.argmax(st[1:, 4])).astype(np.uint8) if n_ > 1 else m
        if m.sum() < 1500: R.append(O[i]); continue
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)); c_, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(m, c_, -1, 1, -1); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)
        d = DD[i]; mo = cv2.remap(m, gx - d[..., 0], gy - d[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]; bg = f * (1 - m[..., None]) + pl * m[..., None]; R.append(np.clip(O[i] * mo + bg * (1 - mo), 0, 255).astype(np.uint8))
    return R
for k in range(len(C) - 1):
    F = [cap.read()[1] for _ in range(C[k + 1] - C[k])]; sh = k + 1 in SH; O = F
    if k + 1 not in SK:
        G = [gray(f) for f in F]; N = len(F)
        FW = [flow(G[i], G[i + 1], sh) for i in range(N - 1)]; BW = [flow(G[i + 1], G[i], sh) for i in range(N - 1)]
        v = np.array([step(f) for f in FW]); n, _ = norm(v); n = np.clip(n, .3, 2.2); U = []
        for i in range(N):                                                       # 한 박자 동안의 움직임(앞뒤 평균)
            a = FW[i] / n[i] if i < N - 1 else None; b = -BW[i - 1] / n[i - 1] if i else None
            U.append(cv2.GaussianBlur(a if b is None else b if a is None else (a + b) / 2, (0, 0), 2))
        r = np.zeros(N); best = (pulse(v), F, None); cur = n
        for it in range(6):
            t = np.concatenate([[0], np.cumsum(cur)]); r += g1(t - np.arange(N), 3.0, mode="nearest") + np.arange(N) - t; r = np.clip(r, -.7, .7); r[0] *= .5; O = []; DD = []
            for i, f in enumerate(F):
                d = (cv2.resize(U[i], (W, H)) * 2 * r[i] * KEEP(U[i])).astype(np.float32); DD.append(d); O.append(cv2.remap(f, gx - d[..., 0], gy - d[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE))
            g = [gray(f) for f in O]; vv = np.array([step(flow(g[i], g[i + 1], sh)) for i in range(N - 1)]); q = pulse(vv)
            if q < best[0]: best = (q, O, DD)
            cur = np.clip(norm(vv)[0], .3, 2.2)
        O = carbg(F, best[1], best[2]) if len(sys.argv) > 7 and best[2] else best[1]; print("컷 %d 들쭉날쭉 %.3f -> %.3f" % (k + 1, pulse(v), best[0]), "가장 큰 밀기 %.2f걸음" % np.abs(r).max(), flush=True)
    for f in O: p.stdin.write(f[..., ::-1].tobytes())
p.stdin.close(); p.wait()

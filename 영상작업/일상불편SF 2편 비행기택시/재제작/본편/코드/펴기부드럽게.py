# -*- coding: utf-8 -*-
"""Wan 영상은 프레임을 복제하지 않아도 움직임이 '조금, 많이, 조금, 많이' 하고 나와 덜컥거린다. 그 박자를 고르게 편다.
python 박자펴기.py 입력.mp4 출력.mp4 "0,81,162,..,688" [흔들림을 나중에 넣은 컷 번호 "3,4"] [건너뛸 컷 "7"]
원리: 광학 흐름으로 프레임 사이 진짜 이동량을 재서 고른 시간표를 만들고, 어긋난 만큼(한 걸음의 절반 이하) 그 프레임 한 장만 움직임을 따라 민다. 섞기·복제 없음."""
import sys, subprocess, cv2, numpy as np, os
SG = float(os.environ.get('SG', '10'))
from scipy.ndimage import gaussian_filter1d as g1
src, dst = sys.argv[1:3]; C = list(map(int, sys.argv[3].split(",")))
SH = set(map(int, filter(None, (sys.argv[4] if len(sys.argv) > 4 else "").split(",")))); SK = set(map(int, filter(None, (sys.argv[5] if len(sys.argv) > 5 else "").split(","))))
D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); cap = cv2.VideoCapture(src)
H, W = int(cap.get(4)), int(cap.get(3)); w, h = W // 2, H // 2
gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
gray = lambda f: cv2.resize(cv2.cvtColor(f, 6), (w, h), interpolation=cv2.INTER_AREA)
def flow(a, b, shake):
    f = D.calc(a, b, None); return f - np.median(f.reshape(-1, 2), 0) if shake else f
def near(u):                                                                     # 움직이는 것과 그 둘레 몇 화소만 1
    m = np.linalg.norm(u, axis=2); m = (m > max(.6, .18 * np.percentile(m, 98))).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.dilate(m, cv2.getStructuringElement(2, (7, 7))).astype(np.float32); return cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.8), (W, H))[..., None]
def soft(u):                                                                     # 움직이는 것의 흐름을 윤곽 바깥으로 퍼뜨려 얼굴·입이 찢어지지 않게
    m = np.linalg.norm(u, axis=2) ** 1.5 + 1e-3; b = cv2.GaussianBlur(u * m[..., None], (0, 0), SG) / cv2.GaussianBlur(m, (0, 0), SG)[..., None]
    k = np.clip(cv2.GaussianBlur(np.linalg.norm(u, axis=2), (0, 0), SG) / (np.linalg.norm(b, axis=2) * .35 + 1e-3), 0, 1)[..., None]; return cv2.GaussianBlur((b * k).astype(np.float32), (0, 0), 4)
def step(f): m = np.linalg.norm(f, axis=2)[::6, ::6].ravel(); return float(np.sort(m)[-len(m) // 6:].mean())
def norm(v): e = g1(v, 3.0); return np.where(e > .5, v / np.maximum(e, .5), 1.0), e
def pulse(v): n, e = norm(v); q = e > .5; return float(np.abs(n - 1)[q].mean()) if q.any() else 0.0
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
    "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", "-bf", "0", dst], stdin=subprocess.PIPE)
for k in range(len(C) - 1):
    F = [cap.read()[1] for _ in range(C[k + 1] - C[k])]; sh = k + 1 in SH; O = F
    if k + 1 not in SK:
        G = [gray(f) for f in F]; N = len(F)
        FW = [flow(G[i], G[i + 1], sh) for i in range(N - 1)]; BW = [flow(G[i + 1], G[i], sh) for i in range(N - 1)]
        v = np.array([step(f) for f in FW]); n, _ = norm(v); n = np.clip(n, .3, 2.2); U = []; NR = []
        for i in range(N):                                                       # 한 박자 동안의 움직임(앞뒤 평균)
            a = FW[i] / n[i] if i < N - 1 else None; b = -BW[i - 1] / n[i - 1] if i else None
            u = a if b is None else b if a is None else (a + b) / 2; U.append(soft(u)); NR.append(near(u))
        r = np.zeros(N); best = (pulse(v), F); cur = n
        for it in range(3):
            t = np.concatenate([[0], np.cumsum(cur)]); r += g1(t - np.arange(N), 3.0, mode="nearest") + np.arange(N) - t; r = np.clip(r, -.6, .6); r[0] *= .5; O = []
            for i, f in enumerate(F):
                d = (cv2.resize(U[i], (W, H)) * 2 * r[i]).astype(np.float32); o = cv2.remap(f, gx - d[..., 0], gy - d[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); O.append((o * NR[i] + f * (1 - NR[i])).round().clip(0, 255).astype(np.uint8))
            g = [gray(f) for f in O]; vv = np.array([step(flow(g[i], g[i + 1], sh)) for i in range(N - 1)]); q = pulse(vv)
            if q < best[0]: best = (q, O)
            cur = np.clip(norm(vv)[0], .3, 2.2)
        O = best[1]; print("컷 %d 들쭉날쭉 %.3f -> %.3f" % (k + 1, pulse(v), best[0]), "가장 큰 밀기 %.2f걸음" % np.abs(r).max(), flush=True)
    for f in O: p.stdin.write(f[..., ::-1].tobytes())
p.stdin.close(); p.wait()

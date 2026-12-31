# -*- coding: utf-8 -*-
r"""동작 시간 재기. D:\AI\ai-toolkit\env\python.exe -X utf8 speed.py [--fps 30] 클립.mp4 [...]
화면을 8x14칸으로 나눠 칸마다 움직임(광학 흐름, 너비 360 기준 픽셀/초)을 재고, 가장 크게 움직인 칸들의 값을 쓴다.
동작 = 가장 빠른 때의 30%를 넘는 이어진 구간,  멈춤 = 8픽셀/초보다 느린 가장 긴 구간"""
import subprocess, sys, cv2, numpy as np
W, H = 360, 640
def runs(m):
    r, s = [], None
    for i, x in enumerate(list(m) + [False]):
        if x and s is None: s = i
        if not x and s is not None: r.append((s, i)); s = None
    return r
def one(f):
    a, b = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout.strip().strip(",").split("/"); fps = FPS or float(a) / float(b)
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout; G = np.frombuffer(p, np.uint8).reshape(-1, H, W); D = cv2.DISOpticalFlow_create(2); v = []
    for x, y in zip(G, G[1:]):
        m = np.linalg.norm(D.calc(x, y, None), axis=2)[:H // 45 * 45, :]; c = m[:14 * 45].reshape(14, 45, 8, 45).mean((1, 3)).ravel(); v.append(np.sort(c)[-3:].mean() * fps)
    v = np.array(v); t = max(8., v.max() * .3); mv = [(s / fps, e / fps) for s, e in runs(v > t) if e - s >= 2 or v[s:e].max() > 40]; st = [(s, e) for s, e in runs(v < 8)]; L = max(st, key=lambda q: q[1] - q[0], default=(0, 0))
    print("%-14s %.2f초  최고 %3.0f  동작 %s  가장 긴 멈춤 %.2f초(%.2f~)" % (f.replace("\\", "/").split("/")[-1], len(G) / fps, v.max(), " ".join("%.2f~%.2f" % q for q in mv) or "없음", (L[1] - L[0]) / fps, L[0] / fps)); print("    " + " ".join("%.0f" % x for x in v))
A = sys.argv[1:]; FPS = 0
if A[0] == "--fps": FPS = float(A[1]); A = A[2:]   # 화면에서 재생할 속도로 잰다
for f in A: one(f)

# -*- coding: utf-8 -*-
"""컷길이맞추기: 클립을 대사 길이에 맞출 때 프레임이 빠지거나 겹치지 않게 30fps 컷을 만든다.
사용: python 컷길이맞추기.py 클립.mp4 결과.mp4 --sec 3.03 [--in 0.25] [--speed 1.0]
  --sec   이 컷이 화면에 나오는 길이(초). 목소리를 먼저 만들고 timeline.json에서 가져온다
  --in    클립에서 쓰기 시작하는 초
  --speed 재생 속도를 직접 정함. 안 쓰면 남은 클립을 --sec에 딱 맞춤
코드에서: from 컷길이맞추기 import fit;  fit(클립, 결과, 초, start=0, speed=None)
원리: 프레임을 번호로 골라 쓰지 않는다. 필요한 시각마다 앞뒤 프레임의 움직임(광학 흐름)으로 그림을 만들고,
Wan 클립의 '조금, 많이, 조금, 많이' 박자도 함께 편다. 속도가 0.95~1.05 밖이면 주의를 띄우고,
0.85~1.20 밖이거나 클립이 모자라면 만들지 않고 몇 장으로 다시 뽑아야 하는지 알려 준다."""
import argparse, math, os, subprocess, sys
import cv2, numpy as np
from scipy.ndimage import gaussian_filter1d as g1
FPS = 30; SLOW, FAST = .85, 1.20
def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=r_frame_rate,nb_read_packets,width,height", "-of", "default=nw=1", f], capture_output=True, text=True, check=True).stdout
    d = dict(l.split("=") for l in r.split()); a, b = d["r_frame_rate"].split("/"); return float(a) / float(b), int(d["nb_read_packets"]), int(d["width"]), int(d["height"])
def plan(src, sec, start=0., speed=None):
    """(출력 장수, 속도, 시작 프레임, 원본 fps). 만들 수 없으면 ValueError"""
    fps, n = probe(src)[:2]; N = round(sec * FPS); s0 = math.ceil(start * fps - 1e-6); have = (n - 1 - s0) / fps; need = (N - 1) / FPS; v = speed or have / need; again = s0 + math.ceil(need * fps - 1e-6) + 1
    if not SLOW <= v <= FAST: raise ValueError(f"{os.path.basename(src)}: {v:.2f}배속은 너무 큽니다. 1배속이 되도록 {again}장으로 다시 뽑거나, 쓸 구간(--in)과 속도(--speed)를 정하세요")
    if need * v > have + 1e-6: raise ValueError(f"{os.path.basename(src)}: 클립이 모자랍니다. 있는 길이 {have:.2f}초, 필요한 길이 {need * v:.2f}초. 1배속 기준 {again}장 이상으로 다시 뽑으세요")
    return N, v, s0, fps
def fit(src, dst, sec, start=0., speed=None):
    N, v, s0, fps = plan(src, sec, start, speed); w, h = probe(src)[2:]
    if not .95 <= v <= 1.05: print(f"  주의 {os.path.basename(src)}: {v:.2f}배속. 되도록 1배속 길이로 다시 뽑으세요", flush=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-map", "0:v:0", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)[s0:]; n = len(F); G = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), (w // 2, h // 2), interpolation=cv2.INTER_AREA) for f in F]
    D = cv2.DISOpticalFlow_create(2); A = [D.calc(a, b, None) for a, b in zip(G, G[1:])]; B = [D.calc(b, a, None) for a, b in zip(G, G[1:])]
    def step(f): m = np.linalg.norm(f, axis=2)[::4, ::4].ravel(); return np.sort(m)[-len(m) // 6:].mean()
    m = np.array([step(a) for a in A]) + .05; u = np.minimum(np.arange(N) / FPS * v * fps, n - 1)            # u = 출력 프레임마다 필요한 원본 위치
    S = np.r_[0, np.cumsum(m)]; s = np.r_[0, np.cumsum(g1(m, 2., mode="nearest"))]; s *= S[-1] / s[-1]            # 이동량을 고르게 편 시간표
    q = np.interp(np.interp(u, np.arange(n), s), S, np.arange(n)); q = np.clip(q, u - .8, u + .8).clip(0, n - 1)
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); up = lambda f: cv2.resize(f, (w, h)) * 2
    warp = lambda im, f: cv2.remap(im, (gx + f[..., 0]).astype(np.float32), (gy + f[..., 1]).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
    for x in q:
        i = min(int(x), n - 2); t = float(x - i)
        if t < .02 or t > .98: o = F[i + (t > .5)]
        else: o = cv2.addWeighted(warp(F[i], -t * up(A[i])), 1 - t, warp(F[i + 1], -(1 - t) * up(B[i])), t, 0)
        p.stdin.write(o.tobytes())
    p.stdin.close()
    if p.wait() or probe(dst)[1] != N: raise RuntimeError("장수가 맞지 않습니다: " + dst)
    return N, v
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("src"); p.add_argument("dst"); p.add_argument("--sec", type=float, required=True); p.add_argument("--in", dest="start", type=float, default=0.); p.add_argument("--speed", type=float); a = p.parse_args()
    try: N, v = fit(a.src, a.dst, a.sec, a.start, a.speed); print(f"완성 {a.dst}: {N}장, {v:.3f}배속")
    except ValueError as e: print("중단", e); sys.exit(1)

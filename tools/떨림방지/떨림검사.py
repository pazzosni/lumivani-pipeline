# -*- coding: utf-8 -*-
"""떨림검사: 프레임이 빠지거나(툭툭 튐) 겹쳐서(멈칫) 움직임이 떨리는 컷을 찾는다.
사용: python 떨림검사.py 영상.mp4 [영상2.mp4 ...] [--cuts 0,81,162,243]   (컷 시작 프레임. 안 쓰면 스스로 찾음)
컷마다  겹침 = 앞 장과 거의 같은 장 수,  들쭉날쭉 = 한 장 사이 이동량이 앞뒤 흐름에서 벗어난 평균 비율.
합격: 겹침 0, 들쭉날쭉 0.07 이하. 0.07~0.15는 '눈으로 확인'(짧은 손짓이나 넣은 흔들림도 이만큼 나온다). 그 위나 겹침이 있으면 불합격. 자막·효과·화면 흔들림을 얹으면 숫자가 부풀거나 가려지니, 얹기 전 클립에서 검사한다.
끝나는 값: 불합격이 하나라도 있으면 1."""
import subprocess, sys
import cv2, numpy as np
from scipy.ndimage import gaussian_filter1d as g1
W, H, LIMIT, LOOK = 360, 640, .07, .15
def info(f):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate", "-of", "default=nw=1:nk=1", f], capture_output=True, text=True, check=True).stdout.split()[0]
    a, b = p.split("/"); return float(a) / float(b)
def load(f):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-map", "0:v:0", "-fps_mode", "passthrough", "-vf", f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W)
def find_cuts(d):
    n = len(d); near = lambda i: np.median(np.r_[d[max(0, i - 8):i], d[i + 1:i + 9]]) if n > 1 else 0
    return [0] + [i + 1 for i in range(n) if d[i] > 18 and d[i] > 4 * near(i)] + [n + 1]
def measure(G):
    """컷 하나(흑백 프레임들) → 겹친 위치, 들쭉날쭉, 움직인 장의 비율"""
    D = cv2.DISOpticalFlow_create(2); v = []
    for a, b in zip(G, G[1:]):
        m = np.linalg.norm(D.calc(a, b, None), axis=2)[::4, ::4].ravel(); v.append(np.sort(m)[-len(m) // 6:].mean())
    v = np.array(v); d = np.array([np.abs(b.astype(np.int16) - a).mean() for a, b in zip(G, G[1:])])
    side = lambda x, i: min(np.median(x[max(0, i - 4):i]) if i else np.inf, np.median(x[i + 1:i + 5]) if i + 1 < len(x) else np.inf)
    dup = [i + 1 for i in range(1, len(v) - 1) if d[i] < .2 * side(d, i) and v[i] < .25 * side(v, i) and side(v, i) > .3]
    s = g1(v, 3); q = s > .3; return dup, float(np.mean(np.abs(v - s)[q] / s[q])) if q.sum() >= 8 else None, float(q.mean())
def check(f, cuts=None, say=True):
    fps = info(f); A = load(f); d = np.array([np.abs(b.astype(np.int16) - a).mean() for a, b in zip(A, A[1:])]); C = cuts or find_cuts(d); C = sorted(set(C + [len(A)])); bad = 0
    if say: print(f"== {f}  {len(A)}장, {fps:.3f}fps, {len(C) - 1}컷")
    for n, (a, b) in enumerate(zip(C, C[1:]), 1):
        if b - a < 12: continue
        dup, r, mv = measure(A[a:b]); ok = not dup and (r is None or r <= LOOK); bad += not ok
        if say: print(f"컷{n:2d} {a / fps:5.1f}~{b / fps:5.1f}초  겹침 {len(dup):2d}  들쭉날쭉 {'  -  ' if r is None else '%.3f' % r}  " + ("움직임 거의 없음, 눈으로 확인" if r is None and ok else "불합격" if not ok else "합격" if r <= LIMIT else "눈으로 확인"))
    return bad
if __name__ == "__main__":
    a = sys.argv[1:]; cuts = None
    if "--cuts" in a: i = a.index("--cuts"); cuts = [int(x) for x in a[i + 1].split(",")]; del a[i:i + 2]
    sys.exit(1 if sum([check(f, cuts) for f in a]) else 0)

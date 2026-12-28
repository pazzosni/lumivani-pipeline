# -*- coding: utf-8 -*-
"""끊김검사.py가 못 잡는 덜컥거림을 잡는다. python 움직임검사.py 영상.mp4 "0,81,...,688" ["3,4"=흔들림을 나중에 넣은 컷]
프레임 사이 실제 이동량(광학 흐름)이 앞뒤 평균에서 얼마나 벗어나는지 잰다. 합격 0.07 이하(흔들림을 넣은 컷은 0.15 이하). 넘으면 박자펴기.py를 쓴다."""
import sys, cv2, numpy as np
from scipy.ndimage import gaussian_filter1d as g1
D = cv2.DISOpticalFlow_create(2); C = list(map(int, sys.argv[2].split(","))); SH = sys.argv[3].split(",") if len(sys.argv) > 3 else []
c = cv2.VideoCapture(sys.argv[1]); G = []
while 1:
    o, f = c.read()
    if not o: break
    G.append(cv2.resize(cv2.cvtColor(f, 6), (360, 640), interpolation=3))
for k in range(len(C) - 1):
    v = []
    for i in range(C[k], C[k + 1] - 1):
        m = np.linalg.norm(D.calc(G[i], G[i + 1], None), axis=2)[::4, ::4].ravel(); v.append(np.sort(m)[-len(m) // 6:].mean())
    v = np.array(v); s = g1(v, 3); q = s > .3; x = np.mean(np.abs(v - s)[q] / s[q]) if q.any() else 0
    print("컷", k + 1, "들쭉날쭉 %.3f" % x, "합격" if x <= (.15 if str(k + 1) in SH else .07) else "불합격")

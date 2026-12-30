# -*- coding: utf-8 -*-
"""확인용 그림. python 확인12.py sheet|cmp   -> 펼침12.jpg / 비교_v10_v12.jpg (이미 있으면 멈춤)"""
import sys, os, numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); V10 = os.path.join(os.path.dirname(H), "시험10_3D", "hd10g"); V12 = os.path.join(H, "hd12g")
def rd(d, f, w):
    a = cv2.imdecode(np.fromfile(os.path.join(d, f"{f:04d}.png"), "u1"), 1)
    a = cv2.resize(a, (w, round(w * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.putText(a, str(f), (6, 26), 0, .8, (0, 0, 0), 4); cv2.putText(a, str(f), (6, 26), 0, .8, (255, 255, 255), 2); return a
def wr(n, a):
    p = os.path.join(H, n); assert not os.path.exists(p), p; cv2.imencode(".jpg", a, [1, 90])[1].tofile(p); print(n, a.shape)
if sys.argv[1] == "sheet":
    c = [rd(V12, f, 270) for f in range(33, 605, 12)]; n = 12; c += [c[0] * 0] * (-len(c) % n)
    wr("펼침12.jpg", np.vstack([np.hstack(c[i:i + n]) for i in range(0, len(c), n)]))
else:
    F = [48, 79, 99, 170, 228, 250, 288, 330, 368, 443]
    wr("비교_v10_v12.jpg", np.vstack([np.hstack([rd(d, f, 360) for f in F]) for d in (V10, V12)]))

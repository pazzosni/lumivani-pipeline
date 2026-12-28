# 머리 움직임 재기: measure.py 폴더  → 장면·자세마다 머리 중심 이동(px)과 회전(도)의 범위. 천천히 다가가는 카메라는 뺀 값과 넣은 값
import sys, os, json, math
d = os.path.abspath(sys.argv[-1]); sys.path.insert(0, d); os.chdir(d)
import numpy as np, people, build as b
from core import *
rec = []; om = people.mat; CUR = {}
op = people.person; ob = people.blit
def blit(fr, k, im, M, a=1.):
    if isinstance(k, tuple) and len(k) == 5 and isinstance(k[3], (int, np.integer)): CUR["M"] = M
people.blit = blit
def person(fr, cam, t, who, bod, *a, **k): op(fr, cam, t, who, bod, *a, **k); rec.append((CUR["s"], bod, a[2], t, cam.copy(), CUR["M"].copy()))
b.person = person
z = lambda *a, **k: None
for n in ("put", "prop", "bg", "desk", "beams", "redalert", "show", "blit", "flash", "ring", "stampin", "slam", "xray", "hookbox", "cluster", "tip", "boardsc"):
    if hasattr(b, n): setattr(b, n, z)
class F:
    size = (W, H); width = W; height = H
    def __getattr__(s, n): return z
for i in range(NF):
    t = i / FPS; k = max(j for j in range(len(b.SC)) if ST[j] <= t + 1e-6); CUR["s"] = k; b.SC[k](F(), t)
out = {}
for s, bod, hh, t, C, M in rec:
    c = M @ np.array([560, 560, 1.]); c0 = np.linalg.inv(C) @ c; j = C[:2, 2]; out.setdefault((s, bod, hh), []).append((t, *c0[:2], *c[:2], math.degrees(math.atan2(M[1, 0], M[0, 0])), np.linalg.norm(M[:2, 1]) / C[0, 0] / hh * 782))
R = []
for k, v in out.items():
    v = np.array(v); r = lambda P: float(np.hypot(*(P.max(0) - P.min(0)))); R.append((k[0], k[1], round(v[0, 0], 2), round(v[-1, 0], 2), round(r(v[:, 1:3]), 1), round(r(v[:, 3:5]), 1), round(float(np.ptp(v[:, 5])), 1), round(100 * float(np.ptp(v[:, 6])), 1)))
for r in R: print(*r)
print("최대", max(r[4] for r in R), max(r[5] for r in R), max(r[6] for r in R), max(r[7] for r in R))

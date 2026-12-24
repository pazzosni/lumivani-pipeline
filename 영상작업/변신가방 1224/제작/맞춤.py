# -*- coding: utf-8 -*-
"""장면 그림들을 C에 픽셀 단위로 맞춘다. python 맞춤.py 장소폴더 C A B ... → 이름_m.png (가장자리 1.2% 잘라 다시 키움). 물체가 있는 가운데는 계산에서 뺀다"""
import sys, os, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates as mc, gaussian_filter as gf
d, ns = sys.argv[1], sys.argv[2:]; W, H = 768, 1344
rd = lambda n: np.asarray(Image.open(os.path.join(d, n+".png")).convert("RGB").resize((W, H), Image.LANCZOS)).astype(float)
def wr(n, x): Image.fromarray(x.clip(0, 255).round().astype("uint8")).crop((9, 16, W-9, H-16)).resize((W, H), Image.LANCZOS).save(os.path.join(d, n+"_m.png"))
Y, X = np.mgrid[0:H, 0:W].astype(float); u, v = (X-W/2)/W, (Y-H/2)/W; J1 = np.stack([np.ones_like(u), u, v], -1)
mk = np.ones((H, W), bool); mk[540:980, 40:] = 0; mk[:8] = mk[-20:] = 0; mk[:, :8] = mk[:, -8:] = 0
c = rd(ns[0]); wr(ns[0], c); g = lambda x, s: gf(x.mean(-1) if x.ndim == 3 else x, s)
def warp(ch, p): return mc(ch, [Y+J1@p[3:], X+J1@p[:3]], order=3 if ch.dtype == float else 1, mode="nearest")
for n in ns[1:]:
    x = rd(n); p = np.zeros(6)
    for s in (6, 3, 1.5):
        cg, xg = g(c, s), g(x, s)
        for _ in range(12):
            w = mc(xg, [Y+J1@p[3:], X+J1@p[:3]], order=1, mode="nearest"); gy, gx = np.gradient(w); e = (cg-w)[mk]; e = e-np.median(e)
            A = np.concatenate([gx[mk][:, None]*J1[mk], gy[mk][:, None]*J1[mk]], 1); wt = 1/(1+(e/8)**2); p += np.linalg.solve(A.T@(A*wt[:, None])+1e-3*np.eye(6), A.T@(wt*e))
    y = np.stack([warp(x[..., k], p) for k in range(3)], -1); f = lambda z: np.abs(z.mean(-1)-c.mean(-1))[mk].mean()
    print(n, "이동 (%.1f, %.1f)px, 차이 %.2f → %.2f" % (p[0], p[3], f(x), f(y)), flush=True); assert np.abs(p).max() < 40; wr(n, y)

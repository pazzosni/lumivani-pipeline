# -*- coding: utf-8 -*-
"""이미 만든 밑그림에서 갈고리·고리 같은 작은 쇠붙이만 다시 칠해 갈아 끼운다. python 부분.py 컷 옛폴더 프레임들 "x0,y0,x1,y1;..." -> _작업/컷"""
import 옮김; from 움직임 import *
import time
k, old, fr, bx = sys.argv[1:5]; c = globals()["C" + k](); M = c.mover(); M.tame = len(sys.argv) > 5; 옮김.CR[:] = [tuple(map(float, b.split(","))) for b in bx.split(";")]
for f in map(int, fr.split(",")):
    t0 = time.time(); sc = c.pose(f); sc.t = f; n = M.frame(sc, disc=False).permute(1, 2, 0); ID = M.lastID; ok = torch.tensor([(not o[6]) and o[7] <= .35 and (not M.tame or (not callable(o[1]) and -.05 < float(o[2][2]) - min(float(a[2][2]) for a in sc.o if a[8] and a[8][0] == 'tory') < 1.45)) for o in sc.o] + [False], device=G)[ID]
    m = NF.interpolate(ok.float()[None, None], (1280, 720), mode="area")[0, 0, ..., None]; b = rd("%s/%03d.png" % (old, f), 720, 1280)[0].permute(1, 2, 0); save((b * (1 - m) + n * m).permute(2, 0, 1), "_작업/%s/%03d.png" % (k, f)); print(k, f, "%.1f초" % (time.time() - t0), flush=True)

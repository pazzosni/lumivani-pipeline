# -*- coding: utf-8 -*-
"""고른 가방만 오려 빈배경 위에 놓는다. 몸통은 차 도장 색으로, 그림자는 빈배경 도로에 곱하기로만. python 가방마무리.py 후보/가방3_03.png 결과"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
D = os.path.dirname(os.path.abspath(__file__)); L = lambda p: np.asarray(Image.open(os.path.join(D, p)).convert("RGB")).astype(float)
X, Y, N = 310, 760, 320; car, full = L("../기준차/수정/앞_1.png"), L("빈배경.png"); big = L(sys.argv[1]); S = big.shape[0]
base = full[Y:Y+N, X:X+N]; B = np.asarray(Image.fromarray(base.astype("uint8")).resize((S, S), Image.LANCZOS)).astype(float); q = S/800
im = Image.new("L", (S, S)); ImageDraw.Draw(im).polygon([(x*q, y*q) for x, y in [(219,306),(226,296),(280,287),(345,293),(470,310),(598,329),(609,342),(608,645),(596,655),(560,672),(545,674),(530,671),(236,582),(228,570)]], fill=255)
body = np.asarray(im) > 0; yy, xx = np.mgrid[:S, :S]/q
hz = (yy > 228) & (yy < 325) & (xx > 330) & (xx < 485); d = nd.gaussian_filter(np.abs(big - B).mean(2), 1.2)
h = nd.binary_closing(hz & (d > 20), iterations=3); lab, n = nd.label(h | body); h = lab == lab[int(450*q), int(400*q)]
white = B.mean(2) > 175                                    # 손잡이 안쪽으로 보이는 도로는 빈배경을 쓴다
m = nd.gaussian_filter(nd.binary_opening(h, iterations=2).astype(float), 1.0)
# 색: 올리브 기운을 빼고 차 문·보닛 도장의 색 비율로
ref = np.median(np.r_[car[860:915, 230:440].reshape(-1, 3), car[1000:1050, 580:640].reshape(-1, 3)], 0); lum = big.mean(2, keepdims=True); me = np.median(big[body], 0)
bag = .88*lum*ref/ref.mean() + .12*big; bag = 255*(bag.clip(0, 255)/255)**.86
print("차 도장", ref, "가방 전", me, "후", np.median(bag[body], 0).round())
dn = lambda a: np.asarray(Image.fromarray(a.clip(0, 255).round().astype("uint8")).resize((N, N), Image.LANCZOS)).astype(float)
a = dn(m*255)[..., None]/255; a[a < .02] = 0
pre = dn(bag*m[..., None] + bag*(1-m[..., None]))
inside = nd.binary_dilation(m > .05, iterations=3); ok = (~inside).astype(float); sm = lambda v: nd.gaussian_filter(v*ok, 7)/(nd.gaussian_filter(ok, 7) + 1e-3)
r = sm(big.mean(2))/np.maximum(sm(B.mean(2)), 1); r = np.where(nd.gaussian_filter(ok, 7) > .03, r, .5); r[yy < 480] = 1
r = np.clip((r - .0)/.96, 0, 1); r = 1 - (1-r)*np.clip((yy-480)/70, 0, 1)*np.where(xx > 612, .75, 1); r = np.where(r > .985, 1, r)
con = nd.gaussian_filter(nd.shift(body.astype(float), (5*q, 0), order=0), 3*q)*(yy > 560); r = r*(1 - .35*con)                 # 바닥에 닿는 좁은 그림자
R = np.asarray(Image.fromarray(r.astype("float32")).resize((N, N), Image.BILINEAR))[..., None]
out = full.copy(); out[Y:Y+N, X:X+N] = base*np.where(R > .985, 1, R)*(1-a) + pre*a; out = out.clip(0, 255).round().astype("uint8")
Image.fromarray(out).save(os.path.join(D, sys.argv[2])); ch = (out != full.astype("uint8")).any(2); ys, xs = np.where(ch); ay, ax = np.where(a[..., 0] > .5)
print("가방 범위 x %d~%d y %d~%d" % (ax.min()+X, ax.max()+X, ay.min()+Y, ay.max()+Y), "바뀐 픽셀 범위 x %d~%d y %d~%d, 전체의 %.2f%%" % (xs.min(), xs.max(), ys.min(), ys.max(), ch.mean()*100))

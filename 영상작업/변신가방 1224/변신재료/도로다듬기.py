# -*- coding: utf-8 -*-
"""합친 빈배경의 도로만 다듬는다: 남은 차 그림자 색 보정, 가운데 차선 곧게, 원본 앞쪽 아스팔트 결을 원근에 맞춰 줄여 입히기.
python 도로다듬기.py 합친그림 결과   (정한 범위 밖은 원본 픽셀 그대로)"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
D = os.path.dirname(os.path.abspath(__file__)); L = lambda p: np.asarray(Image.open(os.path.join(D, p)).convert("RGB")).astype(float)
o, c = L("../기준차/수정/앞_1.png"), L(sys.argv[1]); H, W = o.shape[:2]; yy, xx = np.mgrid[:H, :W].astype(float)
def poly(p):
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(p, fill=255); return np.asarray(m) > 0
def stroke(p, w):
    m = Image.new("L", (W, H)); d = ImageDraw.Draw(m); d.line(p, fill=255, width=w, joint="curve")
    for x, y in p: d.ellipse((x-w/2, y-w/2, x+w/2, y+w/2), fill=255)
    return np.asarray(m) > 0
CAR = [(330,712),(365,692),(480,684),(700,684),(790,712),(870,742),(900,790),(905,945),(885,985),(740,1108),(600,1172),(330,1185),(120,1140),(35,1075),(32,920),(70,850),(110,815),(185,790),(192,755),(255,750)]
road = poly([(0,882),(250,838),(430,806),(640,777),(700,775),(927,775),(927,934),(740,1118),(600,1262),(0,1262)])
fr = (stroke([(22,1040),(50,1092),(120,1138),(220,1158),(330,1162),(480,1156),(600,1146),(690,1110)], 54) | stroke([(897,870),(902,905),(884,950),(850,985)], 46) | stroke([(40,900),(34,1000)], 26)) & road
G = (poly(CAR) & road) | fr
def nconv(im, ok, s):
    k = nd.gaussian_filter(ok.astype(float), s) + 1e-6
    return np.stack([nd.gaussian_filter(im[..., i]*ok, s)/k for i in range(3)], -1)
# 가운데 차선: 원본에 남은 양 끝을 잇는 곧은 선으로 옮긴다
def centre(im, x, yp, r=14):
    v = im[int(yp)-r:int(yp)+r+1, x].mean(1); t = np.clip(v - np.median(v) - 15, 0, None); ys = np.arange(int(yp)-r, int(yp)+r+1)
    return (t*ys).sum()/t.sum() if t.sum() > 20 else np.nan
g = lambda x: 1048 - .317*x
pts = [(x, centre(o, x, g(x))) for x in range(0, 26, 2)] + [(x, centre(o, x, 779, 5)) for x in range(884, 888)]
pts = np.array([p for p in pts if p[1] == p[1]]); k = np.polyfit(pts[:, 0], pts[:, 1], 1); print("곧은 차선", k.round(4), "원본 점", len(pts), "오차", np.abs(np.polyval(k, pts[:, 0]) - pts[:, 1]).max().round(2))
cx = np.array([centre(c, x, g(x) if x < 700 else 820-.346*(x-728)) for x in range(0, 856)]); q = np.polyfit(np.arange(856)[cx == cx], cx[cx == cx], 4); print("후보 차선이 휜 정도 최대 %.1f픽셀" % np.abs(np.polyval(q, np.arange(856)) - np.polyval(k, np.arange(856))).max())
u = np.minimum(xx, 850); near_t = np.abs(yy - np.polyval(k, xx)); half = 7 + 6*(1 - xx/900)
lum = c.mean(2); near_c = np.abs(yy - np.polyval(q, u)) < half + 3; hook = (xx > 846) & (xx < 892) & (yy > 771) & (yy < 795) & road
other = road & ~near_c & ~hook & (lum - nd.median_filter(lum, 41) > 16); other = nd.binary_dilation(nd.binary_opening(other, iterations=1), iterations=1)   # 다른 흰 선은 그대로 둔다
clean = road & ~near_c & ~hook & ~other
low = nconv(c, clean, 5); base = nconv(c, clean & ~nd.binary_dilation(fr, iterations=3), 26)
a = nd.gaussian_filter((fr).astype(float), 7)[..., None]; low = low*(1-a) + base*a
gap = np.clip(nd.gaussian_filter((near_c | hook).astype(float), 2.5)*2, 0, 1)[..., None]; low = low*(1-gap) + nconv(c, clean, (3, 24))*gap      # 선을 지운 자리는 같은 높이의 도로 색으로
# 원본 앞쪽 도로의 결. 소실점(1200,667)에서 k배 떨어진 곳을 줄여 쓰면 원근이 맞는다
src = o - nd.gaussian_filter(o, (9, 9, 0)); rng = np.random.default_rng(7); VY = 667.
S0 = src[1290:1500, 0:370]; TH, TW, B = 900, 2600, 72; tex = np.zeros((TH+B, TW+B, 3)); tw = np.zeros((TH+B, TW+B, 1))      # 조각을 무작위로 겹쳐 반복 없는 큰 결을 만든다
win = np.sin(np.pi*(np.arange(B)+.5)/B); win = (win[:, None]*win[None])[..., None]
for ty in range(0, TH, B//2):
    for tx in range(0, TW, B//2):
        py, px = rng.integers(0, 210-B), rng.integers(0, 370-B); tex[ty:ty+B, tx:tx+B] += S0[py:py+B, px:px+B]*win; tw[ty:ty+B, tx:tx+B] += win**2
tex = tex/np.sqrt(tw+1e-6)
KS = [1.0, 1.35, 1.9, 2.7, 3.9, 5.6]; dist = yy - VY; want = np.clip(700/np.maximum(dist, 1), 1, 5.6)
grain = np.zeros_like(o); lw = np.log(want)
for i, s in enumerate(KS):
    lo = np.log(KS[i-1]) if i else -9; hi = np.log(KS[i+1]) if i < len(KS)-1 else 9; me = np.log(s)
    w = np.where(lw < me, np.clip((lw-lo)/(me-lo), 0, 1), np.clip((hi-lw)/(hi-me), 0, 1)); w = np.sqrt(w)
    if w.max() == 0: continue
    sy = np.clip(dist*s, 0, None) % (TH-80) + 40; sxx = (xx*s + 300*i) % (TW-80) + 40
    f = nd.gaussian_filter(tex, (.42*(s-1), .42*(s-1), 0)) if s > 1 else tex
    grain += w[..., None]*np.stack([nd.map_coordinates(f[..., n], [sy, sxx], order=3, mode="reflect") for n in range(3)], -1)
goal = np.interp(yy[:, 0], [780, 830, 920, 980, 1090, 1200, 1262], [2.8, 3.2, 4.3, 5.4, 7.9, 9.2, 9.6])                # 원본에서 잰 거리별 결 세기
grain *= (goal/np.maximum(grain.mean(2)[:, 100:800].std(1), .5))[:, None, None]
grain = np.clip(grain, -38, 30)
new = low + grain
# 차선 다시 놓기
off = yy - np.polyval(k, xx); prof = np.stack([nd.map_coordinates(c[..., n] - low[..., n], [np.polyval(q, u) + off, u], order=1, mode="nearest") for n in range(3)], -1)
al = np.clip((half + 1 - np.abs(off))/2, 0, 1)*np.clip((888 - xx)/3, 0, 1)
new += (np.clip(prof, 0, None)*al[..., None])
new = np.where(other[..., None], c + .4*grain, new)
m = np.clip(nd.distance_transform_edt(G)/np.where((yy < 800) & (xx > 780), 1, 12), 0, 1); m[:, :] *= 1; m = (m*m*(3-2*m))[..., None]
r = c*(1-m) + new*m
edge = poly(CAR) | G; out = np.where(edge[..., None], r, o).clip(0, 255).round().astype("uint8")
Image.fromarray(out).save(os.path.join(D, sys.argv[2])); print("원본과 똑같은 픽셀 비율 %.1f%%, 손댄 범위 밖 동일: %s" % ((out == o).all(2).mean()*100, (out[~edge] == o[~edge]).all()))
for x, y in ((8,1000),(100,900),(400,900),(300,1000),(600,1050),(300,1110),(850,870)): print((x, y), "결 %.1f" % out[y-8:y+8, max(0,x-8):x+8].mean(2).std(), end="  ")

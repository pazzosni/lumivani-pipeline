# -*- coding: utf-8 -*-
"""v2 차 그림 준비: 재료\\v2\\kL_*.png(옆 차로용), kC_*.png(가운데용)를 오려 내고, 간단한 입체 틀을 그림에 맞춰 재료\\v2\\차.npz 로 저장.
층: 미리 곱한 RGB, 알파, 뒷등 마스크, 옆면 아래쪽(초록 선 빛이 비치는 곳)"""
import os, sys, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as gf, label, binary_opening, distance_transform_edt as edt
from scipy.optimize import minimize
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(os.path.dirname(H), "재료", "v2")
F, HC, Z0, HF = 1700., 8.27, 16.5, .84   # HF: 내려다보는 각도 때문에 높이가 줄어 보이는 비율
hatch = lambda h: [(0, .3, 1), (.02, .95, .98), (.45, h-.04, .74), (.62, .5, 0), (.90, .5, 0)]
# 옆모습 윤곽 [(깊이 비율, 높이 m, 폭 비율)], 폭 m, 길이 m
P = {"sedan": ([(0, .3, 1), (.01, .98, .96), (.16, 1.04, .92), (.33, 1.42, .72), (.62, 1.44, .72), (.80, .98, .90), (.99, .72, .84)], 1.83, 4.7),
 "hatch": ([(0, .3, 1), (.01, .98, .97), (.11, 1.45, .74), (.62, 1.48, .74), (.81, 1.0, .92), (.99, .75, .86)], 1.78, 4.1),
 "suv": ([(0, .3, 1), (.01, 1.1, .97), (.10, 1.66, .76), (.62, 1.70, .76), (.80, 1.12, .92), (.99, .85, .88)], 1.90, 4.7),
 "van": ([(0, .3, 1), (.01, 1.2, 1), (.02, 2.45, .90), (.80, 2.45, .88), (.92, 1.2, .95), (.99, .9, .9)], 2.0, 5.6),
 "truck": ([(0, .5, 1), (.005, 1.5, 1), (.01, 2.75, 1), (.985, 2.74, 1)], 2.05, 5.2),
 "bus": ([(0, .3, 1), (.005, 1.5, 1), (.01, 3.0, .96), (.985, 3.0, .96)], 2.45, 9.5)}
SRC = {"L_blue": ("kL_blue_02", "hatch"), "L_bsedan": ("kL_bsedan2_01", "sedan"), "L_bsuv": ("kL_bsuv_01", "suv"), "L_bus": ("kL_bus_01", "bus"), "L_gsedan": ("kL_gsedan_01", "sedan"), "L_gsuv": ("kL_gsuv_01", "suv"),
 "L_kei": ("kL_kei_01", "hatch"), "L_red": ("kL_red_01", "suv"), "L_sedan": ("kL_sedan_01", "sedan"), "L_truck": ("kL_truck_01", "truck"), "L_van": ("kL_van_01", "van"), "L_whatch": ("kL_whatch_01", "hatch"), "L_wsuv": ("kL_wsuv_01", "suv"),
 "C_blue": ("kC_blue_01", "hatch"), "C_bsedan": ("kC_bsedan_01", "sedan"), "C_gsedan": ("kC_gsedan_01", "sedan"), "C_gsuv": ("kC_gsuv_01", "suv"), "C_mvan": ("kC_mvan_02", "suv"), "C_red": ("kC_red_01", "suv"), "C_sedan": ("kC_sedan_01", "sedan"), "C_truck": ("kC_truck_02", "truck"), "C_whatch": ("kC_whatch_01", "hatch"), "C_wsuv": ("kC_wsuv_02", "suv")}
def pts(kind, L):
    """입체 틀의 점 (좌우 m, 깊이 m, 높이 m). 앞쪽 두 줄은 바닥 점"""
    p, w, _ = P[kind]; o = []
    for sd in (-1, 1):
        o += [(sd*w/2*.97, .02*L, 0), (sd*w/2, .5*L, 0), (sd*w/2*.97, .93*L, 0), (sd*w/2, .5*L, p[0][1]+.55)]
        o += [(sd*w/2*k, u*L, h) for u, h, k in p]
    return np.array(o)
def proj(q, X, z): z = z+q[:, 1]; return np.stack([F*(X+q[:, 0])/z, F*(HC-q[:, 2]*HF)/z], 1)
def hull(p):
    p = sorted(map(tuple, p)); c = lambda o, a, b: (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); r = []
    for s in (p, p[::-1]):
        h = []
        for q in s:
            while len(h) > 1 and c(h[-2], h[-1], q) <= 0: h.pop()
            h.append(q)
        r += h[:-1]
    return r
def key(n):
    a = np.asarray(Image.open(os.path.join(M, n+".png")).convert("RGB")).astype(np.float32); d = a[..., 1]-np.maximum(a[..., 0], a[..., 2]); k = np.where(d > 9, d/np.maximum(a[..., 1], 1), 0)*np.clip((d-30)/40, 0, 1)
    bg = np.median(np.r_[k[:20].ravel(), k[-20:].ravel()]); al = 1-np.clip((k/bg-.28)/.35, 0, 1); l, _ = label(al > .5); s = np.bincount(l.ravel()); s[0] = 0; m = gf((l == s.argmax()).astype(np.float32), 2) > .05
    al = np.clip(gf(al*m, 1.2)*1.7-.7, 0, 1); a[..., 1] = np.minimum(a[..., 1], (a[..., 0]+a[..., 2])/2*1.03+2); lum = a.mean(-1); dk = np.clip((130-lum)/40, 0, 1); a[..., 1] = a[..., 1]*(1-dk)+np.minimum(a[..., 1], a[..., 2]*1.12+5)*dk
    if n[3:7] in ("gsuv", "bsuv", "bsed", "gsed"): lum = a.mean(-1, keepdims=True); w = (dk*.65*(a[..., 0] < a[..., 1]*1.6+12))[..., None]; a = a*(1-w)+lum*w      # 어두운 차의 누런 기운 빼기
    return a, al
def one(it):
    name, (f, kind) = it; a, al = key(f); body = binary_opening(al[::8, ::8] > .5, iterations=5 if kind not in ("truck", "bus") else 3); N = body.shape[0]; _, _, L0 = P[kind]; X0 = -3.5 if name[0] == "L" else 0.
    def sil(v):
        s, tx, ty, L, X = v; q = proj(pts(kind, L), X, Z0)*s+(tx, ty); im = Image.new("L", (N, N)); ImageDraw.Draw(im).polygon([tuple(x) for x in hull(q)], fill=1); return np.asarray(im) > 0
    ys, xs = np.where(body); g = proj(pts(kind, L0), X0, Z0); s = np.ptp(xs)/np.ptp(g[:, 0]); v0 = np.array([s, xs.min()-g[:, 0].min()*s, ys.max()-g[:, 1].max()*s, L0, X0]); best = (9, v0)
    # 평행이동과 X 는 서로 바꿀 수 있으므로 중심 기준으로 다시 잡는다
    def un(u):
        s = v0[0]*np.exp(u[0]*.1); X = np.clip(X0+u[4]*.6, X0-2.5, X0+2.5) if X0 else 0; L = L0*np.exp(np.clip(u[3]*.12, -.35, .35)); q = proj(np.array([[0, 0, 0.]]), X, Z0)[0]; q0 = proj(np.array([[0, 0, 0.]]), X0, Z0)[0]
        return s, v0[1]+q0[0]*v0[0]-q[0]*s+u[1]*2, v0[2]+q0[1]*v0[0]-q[1]*s+u[2]*2, L, X
    def cost(u): m = sil(un(u)); return 1-(m & body).sum()/max(1, (m | body).sum())+.002*float(np.sum(np.square(u[3:])))
    for st in range(4):
        r = minimize(cost, np.random.default_rng(st).normal(0, .8, 5)*(st > 0), method="Nelder-Mead", options={"initial_simplex": None, "maxiter": 500, "xatol": .01, "fatol": 1e-4})
        r = minimize(cost, r.x, method="Nelder-Mead", options={"maxiter": 400, "initial_simplex": r.x+np.vstack([np.zeros(5), np.eye(5)*1.0])})
        if r.fun < best[0]: best = (r.fun, r.x)
    s, tx, ty, L, X = un(best[1]); q = pts(kind, L); uv = (proj(q, X, Z0)*s+(tx, ty))*8+4
    # 뒷등: 뒷면 높이대의 붉은 곳
    b = np.array([[0, 0, .45], [0, 0, 1.25 if kind not in ("truck",) else .9]]); yb = (proj(b, X, Z0)[:, 1]*s+ty)*8; R, G, B = a[..., 0], a[..., 1], a[..., 2]; yy, xx = np.mgrid[0:1024, 0:1024]
    cx = (proj(np.array([[0, 0, .8]]), X, Z0)[0, 0]*s+tx)*8; hw = P[kind][1]/2*F/Z0*s*8; band = (yy < yb[0]+4) & (yy > yb[1]-14); side = np.abs(xx-cx) > hw*.42; side &= np.abs(xx-cx) < hw*1.08
    red = np.clip((R-np.maximum(G, B)*1.7-14)/40, 0, 1) if "red" not in name else np.clip((R-np.maximum(G, B)*1.5-60)/60, 0, 1); lamp = np.clip(gf(red*band*side, 2.0)*1.6, 0, 1)*al
    for bx in {"L_red": ([(185, 572), (227, 595), (285, 612), (322, 642), (312, 655), (240, 655), (187, 637)], [(610, 645), (640, 622), (710, 602), (765, 574), (767, 620), (755, 640), (705, 659), (620, 657)]), "L_truck": ([(277, 797), (345, 797), (345, 830), (277, 830)], [(612, 797), (682, 797), (682, 830), (612, 830)])}.get(name, ()): z = Image.new("L", (1024, 1024)); ImageDraw.Draw(z).polygon(bx, fill=1); lamp = np.maximum(lamp, gf(np.asarray(z).astype(np.float32), 3)*np.clip((R-G)/30+.35, 0, 1)*al)
    # 옆면 아래쪽: 바닥 가장자리에서 60cm 안쪽
    w = np.zeros((1024, 1024), np.float32); n = len(q)//2; im = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(im)
    for o in ((n,) if X0 else (0, n)): d.line([tuple(uv[o+k]) for k in (0, 1, 2)], fill=255, width=6)
    w = np.exp(-(edt(np.asarray(im) == 0)/((.42 if X0 else .2)*F/Z0*s*8))**1.3).astype(np.float32)*al; w *= 1 if X0 else np.clip((np.abs(xx-cx)/hw-.75)/.2, 0, 1)
    print(name, "맞음 %.3f" % (1-best[0]), "L=%.2f X=%.2f" % (L, X), "등 %d" % (lamp > .5).sum(), flush=True)
    return name, np.concatenate([a*al[..., None], al[..., None]*255, lamp[..., None]*255, w[..., None]*255], -1).clip(0, 255).round().astype("uint8"), q, uv, L, X
if __name__ == "__main__":
    with Pool(12) as p: rs = p.map(one, SRC.items(), chunksize=1)
    np.savez(os.path.join(M, "차.npz"), **{k+"|"+t: v for k, im, q, uv, L, X in rs for t, v in (("im", im), ("q", q), ("uv", uv), ("LX", np.array([L, X])))})
    if len(sys.argv) > 1:
        W = 380; o = Image.new("RGB", (W*6, W*4), (90, 90, 90))
        for i, (k, im, q, uv, L, X) in enumerate(rs):
            c = im.astype(np.float32); v = c[..., :3]+(1-c[..., 3:4]/255)*90; v = v*(1-c[..., 4:5]/255)+np.array((255, 255, 0))*c[..., 4:5]/255; v = v*(1-.5*c[..., 5:]/255)+np.array((0, 255, 0))*c[..., 5:]/510
            t = Image.fromarray(v.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(t); n = len(q)//2
            for s in (0, n): d.line([tuple(x) for x in uv[s+4:s+n]], fill=(255, 0, 255), width=5); d.line([tuple(x) for x in uv[s:s+3]], fill=(0, 200, 255), width=5)
            for j in range(4, n): d.line([tuple(uv[j]), tuple(uv[n+j])], fill=(255, 0, 255), width=3)
            d.text((20, 20), k, fill=(255, 255, 255)); o.paste(t.resize((W, W), Image.LANCZOS), (i % 6*W, i//6*W))
        o.save(sys.argv[1], quality=88)

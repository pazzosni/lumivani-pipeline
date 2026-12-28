# -*- coding: utf-8 -*-
"""7컷 v2: 고른 클립(c7v2_mix_02, 프레임은 _작업/c7n/o_*.png)의 문 안 아래쪽을 정해 둔 방(그림/c7v2_end.png)으로 바꾼다.
남자가 가리는 1~25프레임은 초록 배경 그림(12_초록.json, 12b_초록.json -> g*.png)으로 딴다. 결과 _작업/c7n/r_*.png, 영상/c7v2_합성.mp4"""
import os, sys, subprocess, importlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, gaussian_filter1d as gf1, binary_erosion
m = importlib.import_module("문안"); H = m.H; D = os.path.join(H, "_작업", "c7n"); fr = lambda i: m.rd(os.path.join(D, "o_%03d.png" % i))
yy, xx = np.mgrid[0:1280, 0:720]
Q = [(160,556),(153,620),(146,700),(139,780),(135,838),(136.5,843),(134.5,896),(129,906),(127,917),(220,905),(300,894.5),(317,890),(320,880),(322,860),(325,780),(329,680),(331,556)]
box = np.clip(m.poly([(0,0),(120,0),(355,240),(355,330),(0,330)], 3)*(1-m.door)+m.poly([(0,330),(130,330),(100,950),(0,950)], 3), 0, 1)
def man(i):
    if i > 25: return None
    K = m.rd(os.path.join(D, "g%03d_01.png" % i)); f = fr(i); g = K[..., 1]-np.maximum(K[..., 0], K[..., 2]); bg = np.median(g[:150]); mg = np.clip((g/bg-.25)/.5, 0, 1)
    M = m.align(K, f, (gf((mg < .5).astype(float), 4) > .05).astype(float), 15); k = m.warp(np.concatenate([K, 1-mg[..., None]], 2), M); return k
def al(i):
    k = man(i); w = box if k is None else box*(gf(k[..., 3], 6) < .02); return m.align(fr(60), fr(i), w, 15), k
def comp(a):
    i, M, k = a; f = fr(i); r = m.warp(PL, M); A = r[..., 3:]; o = r[..., :3]
    if k is not None:
        a1 = np.clip((gf(k[..., 3], .7)-.35)/.5, 0, 1); kc = k[..., :3].copy(); kc[..., 1] = np.minimum(kc[..., 1], np.maximum(kc[..., 0], kc[..., 2])); core = gf(binary_erosion(a1 > .95, iterations=2).astype(float), .8)[..., None]
        p = f*core+kc*(1-core); o = o*(1-a1[..., None])+p*a1[..., None]
    o = f*(1-A)+o*A; Image.fromarray(np.clip(o, 0, 255).round().astype(np.uint8)).save(os.path.join(D, "r_%03d.png" % i))
P = m.rd(os.path.join(m.G, "c7v2_end.png")); F6 = fr(60)
PL = m.warp(P, np.array([[1, 0, -5.], [0, 173/180, 160-148*173/180]])); gain = F6[565:592, 185:315].mean((0, 1))/PL[565:592, 185:315].mean((0, 1)); PL = np.clip(PL*(1+(gain-1)*(1-gf(np.clip((PL.max(2)-PL.min(2)-95)/40, 0, 1), 1)[..., None])), 0, 255)
PL = np.concatenate([PL, (m.poly(Q)*np.clip((yy-562)/26, 0, 1))[..., None]], 2)
if __name__ == "__main__":
    n = list(range(1, 66))
    with ProcessPoolExecutor(8) as ex:
        R = list(ex.map(al, n)); T = gf1(np.array([r[0] for r in R]), 1.2, axis=0); q = np.array([700, 250.]); print(np.round([t[:, :2]@q+t[:, 2]-q for t in T], 1).tolist()); list(ex.map(comp, [(i, T[j], R[j][1]) for j, i in enumerate(n)]))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "16", "-i", os.path.join(D, "r_%03d.png"), "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", os.path.join(m.H, "..", "영상", "c7v2_합성.mp4")], check=True)

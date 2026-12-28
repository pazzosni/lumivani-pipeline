# -*- coding: utf-8 -*-
"""합성에 쓰는 공통 함수: 초록 배경 걷기, 크기 바꿔 얹기(소수점 위치), 그림자, 필름 입자"""
import os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, label, binary_fill_holes as bf
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); M = os.path.join(R, "재료"); W, HH = 1080, 1920
def rd(p): return np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
def key(p, solid):
    """초록 배경 → 미리 곱한 RGBA. solid 면 안쪽 구멍을 모두 메운다(캡슐 유리)"""
    a = rd(p); k = np.clip((a[..., 1]-np.maximum(a[..., 0], a[..., 2]))/np.maximum(a[..., 1], 1), 0, 1); b = np.median(np.r_[k[:20].ravel(), k[-20:].ravel()]); al = 1-np.clip((k/b-.22)/.40, 0, 1)
    l, _ = label(al > .5); s = np.bincount(l.ravel()); s[0] = 0; m = gf((l == s.argmax()).astype(np.float32), 2) > .05; al = al*m
    if solid: q = bf(al > .5); al = np.maximum(al, gf(q.astype(np.float32), .8)*q)
    al = np.clip(gf(al, .9)*1.5-.5, 0, 1); a[..., 1] = np.minimum(a[..., 1], (a[..., 0]+a[..., 2])/2*1.02+1); ys, xs = np.where(al > .5); B = xs.min()-3, ys.min()-3, xs.max()+4, ys.max()+4
    return np.concatenate([a*al[..., None], al[..., None]*255], -1)[B[1]:B[3], B[0]:B[2]], B
def put(f, s, x, y, w, h, a=1.):
    """s(미리 곱한 RGBA 0~255)를 왼쪽 위 (x,y), 크기 w×h (소수점까지)로 얹는다"""
    sx, sy = w/s.shape[1], h/s.shape[0]; x0, y0 = max(0, int(np.floor(x))-1), max(0, int(np.floor(y))-1); x1, y1 = min(f.shape[1], int(np.ceil(x+w))+1), min(f.shape[0], int(np.ceil(y+h))+1)
    if x1 <= x0 or y1 <= y0: return
    m = int(np.ceil(3/min(sx, sy)))+2; p = np.pad(s, ((m, m), (m, m), (0, 0))); b = ((x0-x)/sx+m, (y0-y)/sy+m, (x1-x)/sx+m, (y1-y)/sy+m)
    t = np.stack([np.asarray(Image.fromarray(p[..., c].astype(np.float32)).resize((x1-x0, y1-y0), Image.BICUBIC if sx > 1 else Image.BILINEAR, box=b)) for c in range(4)], -1).clip(0, 255)*a
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1]*(1-t[..., 3:]/255)+t[..., :3]
def grain(f, i, g=2.4): r = np.random.default_rng(i); n = gf(r.normal(0, 1, (f.shape[0]//2, f.shape[1]//2)), .6).repeat(2, 0).repeat(2, 1); return f+(n*g)[..., None]

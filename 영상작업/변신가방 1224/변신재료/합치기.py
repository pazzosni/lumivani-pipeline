# -*- coding: utf-8 -*-
"""후보를 원본에 맞춰 옮기고 색을 맞춘 뒤, 다각형 안만 넣는다. 밖은 바탕 픽셀 그대로.
python 합치기.py 합치기.json   [{"base","img","out","box"(없으면 전체),"poly":[[x,y]..],"f":번짐(안쪽으로만),"calc":[[..]](맞춤 계산에서 뺄 다각형, 없으면 poly)}]"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
D = os.path.dirname(os.path.abspath(__file__))
def P(size, polys):
    m = Image.new("L", size, 0); d = ImageDraw.Draw(m)
    for q in polys: d.polygon([tuple(p) for p in q], fill=255)
    return np.asarray(m) > 0
def hp(g): return g - nd.gaussian_filter(g, 6)
def shifts(a, b, bad, S=96, R=10):
    """칸마다 b가 a에서 얼마나 어긋났는지(소수점까지)"""
    A, B = hp(a), hp(b); out = []
    for y in range(R, a.shape[0]-S-R, S//2):
        for x in range(R, a.shape[1]-S-R, S//2):
            if bad[y-R:y+S+R, x-R:x+S+R].any(): continue
            t = A[y:y+S, x:x+S]
            if t.std() < 3: continue
            w = B[y-R:y+S+R, x-R:x+S+R]; t0 = t - t.mean()
            c = nd.correlate(w - w.mean(), t0, mode="constant")[S//2:S//2+2*R+1, S//2:S//2+2*R+1] if S < 40 else np.fft.irfft2(np.fft.rfft2(w - w.mean()) * np.conj(np.fft.rfft2(t0, w.shape)), w.shape)[:2*R+1, :2*R+1]
            i, k = np.unravel_index(c.argmax(), c.shape); r = c[i, k] / (np.linalg.norm(t0) * np.linalg.norm(w[i:i+S, k:k+S] - w[i:i+S, k:k+S].mean()) + 1e-6)
            if r < .6 or i in (0, 2*R) or k in (0, 2*R): continue
            sy = .5*(c[i-1,k]-c[i+1,k])/(c[i-1,k]-2*c[i,k]+c[i+1,k]+1e-9); sx = .5*(c[i,k-1]-c[i,k+1])/(c[i,k-1]-2*c[i,k]+c[i,k+1]+1e-9)
            out.append((x+S/2, y+S/2, k-R+sx, i-R+sy, r))
    return np.array(out).reshape(-1, 5)
def fit(s):
    A = np.c_[np.ones(len(s)), s[:, 0], s[:, 1]]; ok = np.ones(len(s), bool)
    for _ in range(5):
        c = np.linalg.lstsq(A[ok], s[ok, 2:4], rcond=None)[0]; e = np.abs(s[:, 2:4] - A @ c).max(1); ok = e < max(.5, 2.5*np.median(e))
    return c, ok
if __name__ == "__main__":
    for j in json.load(open(sys.argv[1], encoding="utf-8")):
        full = np.asarray(Image.open(os.path.join(D, j["base"])).convert("RGB")); H, W = full.shape[:2]
        x0, y0, x1, y1 = j.get("box") or (0, 0, W, H); a = full[y0:y1, x0:x1].astype(float); h, w = a.shape[:2]
        im = Image.open(os.path.join(D, "후보", j["img"])).convert("RGB"); b = np.asarray(im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)).astype(float)
        loc = lambda qs: [[(x-x0, y-y0) for x, y in q] for q in qs]
        m = P((w, h), loc([j["poly"]])); bad = P((w, h), loc(j.get("calc") or [j["poly"]]))
        s = shifts(a.mean(2), b.mean(2), bad)
        if len(s) >= 6:
            c, ok = fit(s); yy, xx = np.mgrid[:h, :w].astype(float)
            dx, dy = (c[0, k] + c[1, k]*xx + c[2, k]*yy for k in (0, 1))
            b = np.stack([nd.map_coordinates(b[..., k], [yy+dy, xx+dx], order=3, mode="nearest") for k in range(3)], -1)
            s2 = shifts(a.mean(2), b.mean(2), bad); r = np.hypot(s2[:, 2], s2[:, 3])
            print(j["out"], "칸 %d개, 맞추기 전 어긋남 중앙 (%.2f, %.2f), 맞춘 뒤 중앙 %.2f 90%% %.2f 최대 %.2f픽셀" % (len(s), *np.median(s[:, 2:4], 0), np.median(r), np.percentile(r, 90), r.max()))
        else: print(j["out"], "맞춤 칸 부족", len(s))
        g = (~bad).astype(float); sg = j.get("sg", 40); k = nd.gaussian_filter(g, sg) + 1e-4      # 둘레 색 차이를 안쪽으로 부드럽게 잇는다
        cor = np.stack([nd.gaussian_filter(np.clip(a[..., i]-b[..., i], -30, 30)*g, sg)/k for i in range(3)], -1)
        print("  색차 평균", cor[m].mean(0).round(1), " 밖의 차이 중앙값 %.1f" % np.median(np.abs(a-b-cor).mean(2)[~bad])); b += np.clip(cor, -25, 25)
        w_ = np.clip(nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] / j.get("f", 14), 0, 1); w_ = (w_*w_*(3-2*w_))[..., None]
        o = full.copy(); o[y0:y1, x0:x1] = (a*(1-w_) + b*w_).clip(0, 255).round().astype("uint8")
        M = np.zeros((H, W), bool); M[y0:y1, x0:x1] = m
        assert (o[~M] == full[~M]).all(); Image.fromarray(o).save(os.path.join(D, j["out"])); print("  다각형 밖 픽셀 원본과 동일:", (~M).sum(), "개")

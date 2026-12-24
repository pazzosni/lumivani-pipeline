# -*- coding: utf-8 -*-
"""고른 그림의 초록 배경을 지우고 진짜 머리를 없앤 몸 PNG 를 만든다.  pick.json: {"이름": {"f":"후보파일", "chin":[x,y], "hh":머리높이, "cut":자를 y, "rx":지울 반폭, "back":0/1}}"""
import os, json, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
H = os.path.dirname(os.path.abspath(__file__)); PK = json.load(open(os.path.join(H, "pick.json"), encoding="utf-8"))
def key(im):
    a = np.asarray(im.convert("RGB")).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = g - np.maximum(r, b)
    kb = np.median(np.concatenate([k[:20, :60].ravel(), k[:20, -60:].ravel()])); al = np.clip(1 - (k - kb * .12) / (kb * .5), 0, 1)
    al = np.clip((al - .15) / .85, 0, 1); al = np.minimum(al, nd.uniform_filter(al, 3) * 1.25).clip(0, 1)
    lab, n = nd.label(al > .3)                                   # 떠 있는 조각 지우기
    if n > 1:
        sz = nd.sum(al > .3, lab, range(1, n + 1)); 
        for i, s in enumerate(sz):
            if s < max(sz) * .01: al[lab == i + 1] = 0
    a[..., 1] = np.minimum(g, np.maximum(r, b) * 1.0 + 4); return np.dstack([a, al * 255]).clip(0, 255).astype(np.uint8)
if __name__ == "__main__":
    for n, p in PK.items():
        im = Image.open(os.path.join(H, "후보", p["f"]))
        if p.get("bg"): im.convert("RGB").filter(ImageFilter.GaussianBlur(p.get("blur", 3))).save(os.path.join(H, "그림", n + ".png")); continue
        o = key(im)
        if "wipe" in p: x0, y0, x1, y1 = p["wipe"]; o[y0:y1, x0:x1, :3] = o[y0 - (y1 - y0) - 4:y0 - 4, x0:x1, :3]      # 옷의 가짜 글자를 위쪽 옷감으로 덮음
        h, w = o.shape[:2]
        if "crop" in p: x0, y0, x1, y1 = p["crop"]; o = o[y0:y1, x0:x1].copy(); o[60:, :, 3] = 255; o = np.concatenate([o, np.repeat(o[-6:-2].mean(0, keepdims=True), 300, 0).astype(np.uint8)], 0); h, w = o.shape[:2]
        if "chin" in p:
            x, y = p["chin"]; x -= p.get("pad", 0); hh = p["hh"]; yy, xx = np.mgrid[:h, :w]
            if "box" in p:                                            # 손과 공을 머리보다 앞에
                x0, y0, x1, y1 = p["box"]; q = o.copy(); z = np.zeros((h, w)); z[y0:y1, x0:x1] = 1; q[..., 3] = (q[..., 3] * z).astype(np.uint8); Image.fromarray(q).save(os.path.join(H, "그림", n + "_front.png"))
            if "front" in p:                                          # 마이크처럼 그림 머리보다 앞에 올 것
                x0, y0, x1, y1 = p["front"]; f = np.zeros((h, w)); lum = o[y0:y1, x0:x1, :3].mean(2); f[y0:y1, x0:x1] = lum < p.get("dark", 80); f = nd.binary_closing(f, iterations=6)
                lb, k = nd.label(f); f = lb == 1 + int(np.argmax(nd.sum(f, lb, range(1, k + 1)))); q = o.copy(); q[..., 3] = (nd.gaussian_filter(nd.binary_dilation(f).astype(float), 1) * 255); Image.fromarray(q).save(os.path.join(H, "그림", n + "_front.png"))
            if p.get("back"): m = np.where((np.abs(xx - x) < p.get("rx", hh * .47)) & (yy > y - hh * 1.6), np.clip((yy - p["cut"]) / 3 + .5, 0, 1), 1)      # 옷깃 위 진짜 목·머리를 없앰
            else: m = np.clip((np.hypot((xx - x) / (p.get("rx", hh * .39)), (yy - y + hh * .5) / (hh * .54)) - 1) * 40, 0, 1)                      # 진짜 머리만 타원으로 없앰
            o[..., 3] = (o[..., 3] * m).astype(np.uint8)
        if "orb" in p:                                                # 응원봉: 유리 속 초록을 빛으로 바꾸고 둘레에 빛을 두름
            x, y, rr = p["orb"]; yy, xx = np.mgrid[:h, :w]; d = np.hypot(xx - x, yy - y); al = o[..., 3:] / 255.; dc = np.clip((rr - d) / 3, 0, 1); gl = np.clip(1 - d / (rr * 2.6), 0, 1) ** 2 * .75; ba = np.maximum(dc, gl)[..., None]; bc = np.where((d < rr)[..., None], [150, 215, 255], [60, 150, 255])
            A_ = al + ba * (1 - al); o = np.dstack([(o[..., :3] * al + bc * ba * (1 - al)) / np.maximum(A_, 1e-4), A_ * 255]).clip(0, 255).astype(np.uint8)
            c = (np.clip((rr * .86 - d) / (rr * .3), 0, 1) * .9)[..., None]; o = np.dstack([o[..., :3] * (1 - c) + np.array([190, 232, 255]) * c, o[..., 3:]]).astype(np.uint8)      # 속 무늬를 빛으로 덮음
        if "solid" in p: o[p["solid"]:, :, 3] = 255                   # 책상은 비치지 않게
        if "pad" in p:                                                # 책상을 양옆으로 늘림
            q = p["pad"]; L = np.repeat(o[:, 2:12].mean(1, keepdims=True), q, 1); R = np.repeat(o[:, -12:-2].mean(1, keepdims=True), q, 1); o = np.concatenate([L, o, R], 1).astype(np.uint8); o = np.concatenate([o, np.repeat(o[-6:-2].mean(0, keepdims=True), 260, 0).astype(np.uint8)], 0)
        if p.get("ext", 1) and "chin" in p: o = np.concatenate([o, np.repeat(o[-5:-2].mean(0, keepdims=True), 420, 0).astype(np.uint8)], 0)      # 옷을 아래로 이어 늘림(흐르는 자막 아래 어두운 곳)
        Image.fromarray(o).save(os.path.join(H, "그림", n + ".png"))

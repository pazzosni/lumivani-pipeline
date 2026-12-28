# -*- coding: utf-8 -*-
"""고른 후보에서 바뀐 자리만 원본에 되돌려 넣는다. python 붙이기.py 붙이기.json
[{"src","out","parts":[{"img","box","polys":[[[x,y],..]..](원본 좌표),"f":번짐}]}]  다각형 밖은 원본 픽셀 그대로"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
for j in json.load(open(sys.argv[1], encoding="utf-8")):
    im = Image.open(os.path.join(D, j["src"])).convert("RGB")
    for p in j["parts"]:
        x0, y0, x1, y1 = p["box"]; c = Image.open(os.path.join(D, "후보", p["img"])).convert("RGB").resize((x1-x0, y1-y0), Image.LANCZOS)
        base = im.crop(p["box"]); a, b = np.asarray(base).astype(float), np.asarray(c).astype(float); b0 = b
        for q in p["polys"]:
            m = Image.new("L", base.size, 0); ImageDraw.Draw(m).polygon([(x-x0, y-y0) for x, y in q], fill=255); f = p.get("f", 4)
            ring = (np.asarray(m.filter(ImageFilter.MaxFilter(13))) > 0) & (np.asarray(m) == 0)
            best = (1e9, 0, 0)                    # 둘레가 가장 잘 맞는 자리로 최대 9픽셀 옮긴다
            for dy in range(-p.get("r", 9), p.get("r", 9) + 1):
                for dx in range(-p.get("r", 9), p.get("r", 9) + 1):
                    e = (a - np.roll(b0, (dy, dx), (0, 1)))[ring]; e = np.abs(e - np.median(e, axis=0)).mean() + .02 * (abs(dx) + abs(dy))
                    if e < best[0]: best = (e, dy, dx)
            b = np.roll(b0, best[1:], (0, 1))
            d = np.median((a - b)[ring], axis=0); d = np.clip(d, -25, 25)     # 둘레 색 차이만큼 보정
            w = np.asarray(m.filter(ImageFilter.GaussianBlur(f))).astype(float)[..., None] / 255
            a = a * (1 - w) + (b + d) * w
            print(j["out"], p["img"], "옮김", best[1:], "색차", d.round(1), "둘레오차 %.1f" % np.abs((a - np.asarray(base))[ring]).mean())
        im.paste(Image.fromarray(a.clip(0, 255).round().astype("uint8")), (x0, y0))
    im.save(os.path.join(D, j["out"]))

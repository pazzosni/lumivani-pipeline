# -*- coding: utf-8 -*-
"""합치기 시험용 임시 그림과 sources_시험.json (진짜 그림 아님)"""
import os, json, numpy as np
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "임시그림")
def bg(w, h, top, bot):
    k = np.linspace(0, 1, h)[:, None, None]; im = Image.fromarray(np.broadcast_to(np.array(top) * (1 - k) + np.array(bot) * k, (h, w, 3)).astype("uint8")); d = ImageDraw.Draw(im)
    for x in range(0, w, 100): d.line([(x, 0), (x, h)], fill=tuple(int(v * .9) for v in bot))
    for y in range(0, h, 100): d.line([(0, y), (w, y)], fill=tuple(int(v * .9) for v in bot))
    return im
def who(im, x, y, h, cat):   # (x,y)=상자 왼쪽 위, h=높이, 폭=.85h
    d = ImageDraw.Draw(im); c = (238, 140, 50) if cat else (240, 226, 200); s = (40, 160, 150) if cat else (230, 170, 40); e = .12 if cat else .34; w = .85 * h; m = x + w * .42
    for q in (-1, 1): d.polygon([(m + q * .2 * h - .07 * h, y + e * h + .06 * h), (m + q * .2 * h + .07 * h, y + e * h + .06 * h), (m + q * .2 * h, y)], fill=c)
    d.ellipse([m - .27 * h, y + e * h, m + .27 * h, y + (e + .42) * h], fill=c); d.rectangle([m - .2 * h, y + (e + .38) * h, m + .2 * h, y + (e + .46) * h], fill=s); d.ellipse([m - .23 * h, y + (e + .42) * h, m + .23 * h, y + h], fill=c)
    for q in (-1, 1): d.ellipse([m + q * .11 * h - .04 * h, y + (e + .16) * h, m + q * .11 * h + .04 * h, y + (e + .24) * h], fill=(30, 20, 20))
    d.rectangle([x + w * .78, y + .55 * h, x + w, y + .75 * h], fill=(250, 250, 250), outline=(60, 60, 60), width=6); return [round(x), round(y), round(x + w), round(y + h)], [round(x + w), round(y + .65 * h)]
J = {}; C = {"01_겨울부엌": ((230, 200, 160), (150, 100, 70)), "02_눈오는언덕": ((190, 220, 245), (245, 250, 255)), "03_영상작업실": ((24, 28, 48), (50, 44, 56))}
for k, c in C.items():
    im = bg(4224, 2376, *c); L, _ = who(im, 850, 850, 620, True); R, _ = who(im, 2900, 830, 640, False); im.save(os.path.join(D, k + ".png")); J[k] = dict(type="single", src="시험/임시그림/" + k + ".png", L=L, R=R)
P = {"04_옆집단면": ("wall", ((235, 205, 170), (170, 120, 80)), ((200, 235, 210), (90, 150, 100))), "05_종이컵전화": ("cups", ((255, 200, 140), (150, 120, 140)), ((160, 210, 245), (110, 180, 90))),
     "06_낮과밤": ("diag", ((130, 205, 250), (120, 190, 90)), ((16, 20, 56), (40, 44, 70))), "07_바다와우주": ("diag", ((90, 220, 220), (10, 90, 140)), ((60, 30, 110), (16, 14, 50))), "08_추격전": ("chase", ((90, 200, 190), (40, 150, 145)), ((250, 210, 90), (230, 170, 40)))}
for k, (t, a, b) in P.items():
    e = dict(type=t)
    for n, c, cat in (("L", a, True), ("R", b, False)):
        im = bg(2656, 2656, *c); e[n], cup = who(im, 1060, 1000, 620, cat); f = k[:2] + n + ".png"; im.save(os.path.join(D, f)); e["src" + n] = "시험/임시그림/" + f
        if t == "cups": e["cup" + n] = cup if cat else [e[n][0], cup[1]]
    J[k] = e
json.dump(J, open(os.path.join(H, "sources_시험.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

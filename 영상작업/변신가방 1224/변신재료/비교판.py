# -*- coding: utf-8 -*-
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); F = ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", 22); O = lambda p: Image.open(os.path.join(D, p)).convert("RGB")
rows = [("full", [("원본", "../기준차/수정/앞_1.png"), ("고른 빈배경", "빈배경.png"), ("고른 가방", "가방_닫힘.png")] + [("배경 1차 %d (밀림)" % i, "후보/배경_0%d.png" % i) for i in (2, 4)]),
        ("road", [("배경 2차 %d" % i + (" ← 고름" if i == 1 else ""), "후보/배경고정합침_0%d.png" % i) for i in range(1, 5)])] + \
       [("bag", [("%s %d" % (t, i) + (" ← 고름" if (n, i) == ("가방3", 3) else ""), "후보/%s합침_0%d.png" % (n, i)) for i in range(1, 5)]) for t, n in (("가방 1차", "가방"), ("가방 2차", "가방2"), ("가방 3차", "가방3"))]
box = {"full": None, "road": (0, 640, 928, 1240), "bag": (330, 800, 630, 1060)}; out = []; W = 1960
for k, r in rows:
    w = W//len(r) - 6; c = []
    for t, p in r:
        m = O(p); m = m.crop(box[k]) if box[k] else m; m = m.resize((w, w*m.height//m.width), Image.LANCZOS); s = Image.new("RGB", (w+6, m.height+34), "white"); s.paste(m, (3, 32)); ImageDraw.Draw(s).text((6, 1), t, font=F, fill="black"); c.append(s)
    b = Image.new("RGB", (W, c[0].height), "white"); [b.paste(s, (i*(w+6), 0)) for i, s in enumerate(c)]; out.append(b)
S = Image.new("RGB", (W, sum(b.height for b in out)), "white"); y = 0
for b in out: S.paste(b, (0, y)); y += b.height
S.save(os.path.join(D, "재료비교.jpg"), quality=90); print(S.size)
a, e, g = (np.asarray(O(p)).astype(int) for p in ("../기준차/수정/앞_1.png", "빈배경.png", "가방_닫힘.png")); print(a.shape, e.shape, g.shape)
for n, u, v in (("원본-빈배경", a, e), ("빈배경-가방", e, g)):
    d = np.abs(u-v).max(2); ys, xs = np.where(d > 0); print(n, "같은 픽셀 %.2f%%" % ((d == 0).mean()*100), "바뀐 범위 x %d~%d y %d~%d" % (xs.min(), xs.max(), ys.min(), ys.max()), "위쪽(0~680) 최대차", d[:680].max(), "아래쪽(1262~) 최대차", d[1262:].max())

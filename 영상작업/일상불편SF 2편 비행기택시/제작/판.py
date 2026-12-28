# -*- coding: utf-8 -*-
"""그림 여러 장을 한 판으로. python 판.py 결과.jpg 칸너비 한줄칸수 그림..."""
import sys, os
from PIL import Image, ImageDraw
o, w, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = [Image.open(f).convert("RGB") for f in sys.argv[4:]]
L = [i.resize((w, round(i.height*w/i.width)), Image.LANCZOS) for i in L]; h = max(i.height for i in L); s = Image.new("RGB", (w*n, h*-(-len(L)//n)))
for k, (i, f) in enumerate(zip(L, sys.argv[4:])): s.paste(i, (k % n*w, k//n*h)); ImageDraw.Draw(s).text((k % n*w+5, k//n*h+5), os.path.basename(f), fill="yellow", stroke_width=2, stroke_fill="black")
s.save(o, quality=88)

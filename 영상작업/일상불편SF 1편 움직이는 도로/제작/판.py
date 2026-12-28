# -*- coding: utf-8 -*-
"""비교판. python 판.py 결과.jpg 칸높이 그림들..."""
import sys
from PIL import Image, ImageDraw
import os
o, h, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
im = [Image.open(f).convert("RGB") for f in fs]; im = [i.resize((round(i.width*h/i.height), h)) for i in im]
s = Image.new("RGB", (sum(i.width+4 for i in im), h), "white"); x = 0; d = ImageDraw.Draw(s)
for i, f in zip(im, fs): s.paste(i, (x, 0)); d.rectangle((x,0,x+130,14),fill="black"); d.text((x+2, 1), os.path.basename(f)[:22], fill="yellow"); x += i.width+4
s.save(o, quality=88)

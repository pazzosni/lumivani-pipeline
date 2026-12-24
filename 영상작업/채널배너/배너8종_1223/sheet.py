# -*- coding: utf-8 -*-
"""후보 모아보기: sheet.py 결과.jpg 칸폭 열수 파일..."""
import sys, os
from PIL import Image, ImageDraw
o, w, n, fs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
ims = [Image.open(f).convert("RGB") for f in fs]; ims = [i.resize((w, round(i.height * w / i.width))) for i in ims]; h = max(i.height for i in ims)
S = Image.new("RGB", (w * n, h * -(-len(ims) // n)))
for k, (i, f) in enumerate(zip(ims, fs)): S.paste(i, (k % n * w, k // n * h)); ImageDraw.Draw(S).text((k % n * w + 6, k // n * h + 4), os.path.basename(f)[:3] + os.path.basename(f)[-6:-4], fill="red", font_size=34)
S.save(o, quality=88)

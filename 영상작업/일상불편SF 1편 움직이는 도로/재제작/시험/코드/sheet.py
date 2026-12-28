"""python sheet.py 결과.jpg 칸수 너비 그림들..."""
import sys, os
from PIL import Image, ImageDraw
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]
ims = [Image.open(f).convert("RGB") for f in fs]; h = max(int(w * i.height / i.width) for i in ims)
S = Image.new("RGB", (c * w, -(-len(ims) // c) * h))
for k, (i, f) in enumerate(zip(ims, fs)):
    i = i.resize((w, int(w * i.height / i.width)), 3); ImageDraw.Draw(i).text((4, 4), os.path.splitext(os.path.basename(f))[0].encode("ascii", "ignore").decode(), fill=(255, 0, 0)); S.paste(i, (k % c * w, k // c * h))
S.save(o, quality=90)

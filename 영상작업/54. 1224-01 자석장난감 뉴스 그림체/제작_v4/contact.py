# -*- coding: utf-8 -*-
"""완성본에서 실제 프레임을 뽑아 장면 모음 만들기: contact.py 영상 나갈jpg 열수 시각,시각..."""
import sys, subprocess, io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
v, out, n, ts = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4].split(",")
def g(t): return Image.open(io.BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", t, "-i", v, "-frames:v", "1", "-vf", "scale=400:-2", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout)).convert("RGB")
with ThreadPoolExecutor(8) as ex: im = list(ex.map(g, ts))
h = im[0].height; S = Image.new("RGB", (404 * n, (h + 34) * -(-len(im) // n)), (20, 20, 24)); d = ImageDraw.Draw(S); f = ImageFont.truetype("arialbd.ttf", 24)
for i, (a, t) in enumerate(zip(im, ts)): x, y = i % n * 404, i // n * (h + 34); d.text((x + 8, y + 4), t + "s", (255, 255, 255), f); S.paste(a, (x + 2, y + 34))
S.save(out, quality=90)

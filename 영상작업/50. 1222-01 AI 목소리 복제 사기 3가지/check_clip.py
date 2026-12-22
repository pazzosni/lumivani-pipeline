# -*- coding: utf-8 -*-
"""영상 찐빠 검수용: 초당 8장 뽑아 전체 격자 + 얼굴 확대 격자(preview/chk_<이름>_full.jpg, _face.jpg). 사용: python check_clip.py v_hA_01 [x0 y0 x1 y1 얼굴 영역 비율]"""
import os, sys, subprocess, glob, shutil
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); n = sys.argv[1]; box = list(map(float, sys.argv[2:6])) if len(sys.argv) > 5 else [0, .1, 1, .6]
d = os.path.join(H, "_chk", n); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(H, "후보v2", n + ".mp4"), "-vf", "fps=8", os.path.join(d, "%03d.png")], check=True)
fs = sorted(glob.glob(os.path.join(d, "*.png"))); ims = [Image.open(f).convert("RGB") for f in fs]
def grid(tiles, cols, out):
    w, h = tiles[0].size; rows = (len(tiles) + cols - 1) // cols; g = Image.new("RGB", (w * cols, h * rows), "white")
    for i, t in enumerate(tiles): g.paste(t, ((i % cols) * w, (i // cols) * h))
    g.save(out, quality=86)
grid([i.resize((180, 320)) for i in ims], 10, os.path.join(H, "preview", f"chk_{n}_full.jpg"))
W, Hh = ims[0].size; b = (int(box[0] * W), int(box[1] * Hh), int(box[2] * W), int(box[3] * Hh))
fc = [i.crop(b) for i in ims]; k = 300 / fc[0].width; fc = [f.resize((300, int(f.height * k))) for f in fc]
grid(fc, 6, os.path.join(H, "preview", f"chk_{n}_face.jpg")); print(len(ims), "frames")

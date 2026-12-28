# -*- coding: utf-8 -*-
"""영상 프레임 펼치기. python 펼치기.py 결과.jpg 열수 간격 영상... (영상마다 한 줄 이상)"""
import sys, subprocess, numpy as np
from PIL import Image
o, c, st = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); W, H = 288, 512; rows = []
for f in sys.argv[4:]:
    b = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-vf", "scale=%d:%d" % (W, H), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(b, "uint8").reshape(-1, H, W, 3); s = list(a[::st])+([] if (len(a)-1) % st == 0 else [a[-1]])
    while len(s) % c: s.append(np.full((H, W, 3), 255, "uint8"))
    rows += [np.concatenate(s[i:i+c], 1) for i in range(0, len(s), c)]
Image.fromarray(np.concatenate(rows)).save(o, quality=85)

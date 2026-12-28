# -*- coding: utf-8 -*-
"""7컷 v2 마무리: 모래 점무늬를 부드럽게 하고(8~13프레임), 16fps를 15fps로 살짝 늦춰 한 프레임이 늘 2칸씩 나오게 한다.
사이 칸은 보간 그림이 깨끗한 곳만 쓰고, 찢어지는 곳(BAD)은 앞 원본을 한 번 더 쓴다. python 해변30.py mid|make"""
import os, sys, glob, shutil, subprocess, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as gf
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "_작업", "c7n"); J = os.path.join(H, "_작업", "c7j"); os.makedirs(J, exist_ok=True)
BAD = {6, 7, 11, 13, 14, 16, *range(18, 29), 31, 40, 41, 43}      # 보간을 쓰지 않을 앞 프레임 번호
SP = {8: [(205,160),(270,150),(290,175),(300,270),(205,270)], 9: [(180,130),(265,105),(285,170),(300,270),(185,270)], 10: [(120,105),(250,60),(280,110),(285,170),(300,270),(130,230)], 11: [(110,105),(250,60),(285,110),(300,170),(310,280),(120,250)], 12: [(200,125),(280,115),(285,170),(292,240),(130,300),(110,230)], 13: [(185,140),(285,140),(275,175),(275,290),(110,290),(110,225)]}
ff = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
if sys.argv[1] == "mid":
    for i in range(1, 66):
        a = np.asarray(Image.open(os.path.join(D, "r_%03d.png" % i)).convert("RGB")).astype(float)
        if i in SP:
            m = Image.new("L", (720, 1280)); ImageDraw.Draw(m).polygon([(180+x/1.2, 780+y/1.2) for x, y in SP[i]], fill=255); m = gf(np.asarray(m).astype(float)/255, 5)[..., None]; a = a*(1-m)+gf(a, (3.2, 3.2, 0))*m
        Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8)).save(os.path.join(J, "a_%03d.png" % i))
    ff("-framerate", "15", "-i", os.path.join(J, "a_%03d.png"), "-vf", "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=umh:mb_size=16:search_param=48:vsbmc=1", os.path.join(J, "b_%03d.png"))
else:
    n = 0
    for i in range(1, 64):
        for p in ("a_%03d.png" % i, "a_%03d.png" % i if i in BAD else "b_%03d.png" % (2*i)): n += 1; shutil.copy2(os.path.join(J, p), os.path.join(J, "z_%03d.png" % n))
    ff("-framerate", "30", "-i", os.path.join(J, "z_%03d.png"), "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", os.path.join(H, "..", "영상", "c7v2_30fps.mp4")); print("완료", n)

# -*- coding: utf-8 -*-
"""로고·글자 자국 지우기 (그래픽카드 안 씀). 네모 위·아래 줄 색을 이어서 채운다. python 지우기.py 원본 결과 x0,y0,x1,y1 [...]"""
import sys, os, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float); rng = np.random.default_rng(1)
assert not os.path.exists(sys.argv[2]), "이미 있는 파일"
for b in sys.argv[3:]:
    x0, y0, x1, y1 = map(int, b.split(",")); t = np.linspace(0, 1, y1-y0)[:, None, None]
    top = a[y0-4:y0, x0:x1].mean(0)[None]; bot = a[y1:y1+4, x0:x1].mean(0)[None]
    a[y0:y1, x0:x1] = top*(1-t)+bot*t + rng.normal(0, 1.2, (y1-y0, x1-x0, 1))
Image.fromarray(a.clip(0, 255).astype("uint8")).save(sys.argv[2])

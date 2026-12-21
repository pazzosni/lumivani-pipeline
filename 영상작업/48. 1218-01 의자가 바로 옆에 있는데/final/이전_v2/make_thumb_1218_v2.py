# -*- coding: utf-8 -*-
"""1218-01 썸네일 v2 — w2 3.0초(냉장고 문에 매달린 루미 + 왼쪽 구석 의자) + 구석 의자 노란 빛 테두리 + 의자 말풍선 "I'm RIGHT HERE."
글자는 인스타 격자에서 안 잘리는 240~1680 안, 루미 머리(대략 x 300~640, y 540~840)를 가리지 않게"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
import icon_fx as fx
sys.argv = sys.argv[:1]
import build_1218 as B
H_ = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; T = 3.0
src = os.path.join(H_, "_build", "thumb_src.png")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(T), "-i", os.path.join(H_, "1218-01_w2.mp4"), "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos", src], check=True)
o = Image.open(src).convert("RGBA")
g = Image.new("L", (1, H)); [g.putpixel((0, y), int(175 * max(0, 1 - y / 640))) for y in range(H)]       # 위쪽만 어둡게(글자 읽히게)
s = Image.new("RGBA", (W, H), (0, 0, 0, 255)); s.putalpha(g.resize((W, H))); o.alpha_composite(s)

# 구석 의자 모양(_build/geo/w2_grid.png 에서 잼) → 노란 테두리 + 빛 번짐
m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
d.rounded_rectangle((22, 1003, 206, 1083), radius=10, fill=255)                      # 등받이
d.rectangle((30, 1080, 51, 1392), fill=255); d.rectangle((179, 1080, 201, 1382), fill=255)   # 뒤 기둥
d.rectangle((36, 1195, 251, 1228), fill=255)                                         # 좌판
d.rectangle((64, 1225, 86, 1422), fill=255); d.rectangle((224, 1225, 246, 1412), fill=255)   # 앞 다리
d.rectangle((40, 1254, 222, 1292), fill=255)                                         # 가로대
m = np.asarray(m) > 127
ring = nd.binary_dilation(m, iterations=9) & ~nd.binary_dilation(m, iterations=2)
line = np.asarray(Image.fromarray((ring * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255
glow = np.asarray(Image.fromarray((nd.binary_dilation(m, iterations=10) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24))).astype(float) / 255
al = np.clip(np.maximum(np.clip(glow * 1.2, 0, 1) * (1 - m * .8), line), 0, 1)
col = np.zeros((H, W, 3)); col[:] = (255, 205, 30); col[line > .35] = (255, 240, 130)
o.alpha_composite(Image.fromarray(np.dstack([col, al * 255]).astype(np.uint8)))

# 의자 말풍선 — 의자 위, 꼬리는 등받이로
im, tipl, _ = B.bubble(250, 190, (120, 995), 160, 830, B.words(["I'm", ("RIGHT", B.RED), "HERE."], 46))
o.alpha_composite(im, (int(120 - tipl[0]), int(995 - tipl[1])))

d = ImageDraw.Draw(o)
for t, y, c in (("THE CHAIR WAS", 330, (255, 255, 255)), ("RIGHT THERE", 448, (255, 214, 0))):
    z = 124; f = ImageFont.truetype(fx.XB, z)
    while f.getlength(t) > W - 90: z -= 2; f = ImageFont.truetype(fx.XB, z)
    b = d.textbbox((0, 0), t, font=f); d.text(((W - b[0] - b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=f, fill=c, stroke_width=9, stroke_fill=(0, 0, 0))
fx.put(o, fx.pill("ATTEMPT #1...", 66, fx.YELLOW, (0, 0, 0)), W / 2, 1640)
os.makedirs(os.path.join(H_, "final"), exist_ok=True)
for p in ("1218-01_thumb.jpg", "final/1218-01_thumb.jpg"): o.convert("RGB").save(os.path.join(H_, p), quality=93)
print("OK")

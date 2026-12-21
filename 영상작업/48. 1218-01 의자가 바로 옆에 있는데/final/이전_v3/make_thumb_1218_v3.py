# -*- coding: utf-8 -*-
"""1218-01 썸네일 v3 — w4 2.15초(냉장고 문을 기어올라 앞발이 빨간 통 바로 아래까지 닿을 뻔) + 구석 의자 노란 빛 테두리 + 의자 말풍선 "I'm RIGHT HERE."
루미 머리가 위쪽(y 300~690)이라 제목은 아래 바닥 쪽으로, 인스타 격자 240~1680 안"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
import icon_fx as fx
sys.argv = sys.argv[:1]
import build_1218 as B
H_ = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; T = 2.15
src = os.path.join(H_, "_build", "thumb_src.png")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(T), "-i", os.path.join(H_, "1218-01_w4.mp4"), "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos", src], check=True)
o = Image.open(src).convert("RGBA")
g = Image.new("L", (1, H)); [g.putpixel((0, y), int(185 * max(0, (y - 1180) / 740))) for y in range(H)]       # 위쪽만 어둡게(글자 읽히게)
s = Image.new("RGBA", (W, H), (0, 0, 0, 255)); s.putalpha(g.resize((W, H))); o.alpha_composite(s)

# 구석 의자 모양(_build/geo/w4_grid.png 에서 잼) → 노란 테두리 + 빛 번짐
m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
d.rounded_rectangle((33, 895, 226, 936), radius=12, fill=255)                         # 등받이 윗판
d.rectangle((50, 930, 63, 1160), fill=255); d.rectangle((194, 930, 208, 1150), fill=255)    # 등받이 기둥
d.rectangle((70, 1055, 205, 1068), fill=255)                                          # 등받이 아래 가로대
d.rectangle((40, 1110, 239, 1137), fill=255)                                          # 좌판
d.polygon([(50, 1135), (76, 1135), (66, 1322), (45, 1322)], fill=255); d.polygon([(200, 1135), (222, 1135), (239, 1316), (220, 1316)], fill=255)   # 다리
d.rectangle((70, 1202, 216, 1214), fill=255)                                          # 다리 가로대
m = np.asarray(m) > 127
ring = nd.binary_dilation(m, iterations=9) & ~nd.binary_dilation(m, iterations=2)
line = np.asarray(Image.fromarray((ring * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255
glow = np.asarray(Image.fromarray((nd.binary_dilation(m, iterations=10) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24))).astype(float) / 255
al = np.clip(np.maximum(np.clip(glow * 1.2, 0, 1) * (1 - m * .8), line), 0, 1)
col = np.zeros((H, W, 3)); col[:] = (255, 205, 30); col[line > .35] = (255, 240, 130)
o.alpha_composite(Image.fromarray(np.dstack([col, al * 255]).astype(np.uint8)))

# 의자 말풍선 — 의자 위, 꼬리는 등받이로
im, tipl, _ = B.bubble(250, 190, (110, 888), 150, 735, B.words(["I'm", ("RIGHT", B.RED), "HERE."], 46))
o.alpha_composite(im, (int(110 - tipl[0]), int(888 - tipl[1])))

d = ImageDraw.Draw(o)
for t, y, c in (("THE CHAIR WAS", 1420, (255, 255, 255)), ("RIGHT THERE", 1538, (255, 214, 0))):
    z = 124; f = ImageFont.truetype(fx.XB, z)
    while f.getlength(t) > W - 90: z -= 2; f = ImageFont.truetype(fx.XB, z)
    b = d.textbbox((0, 0), t, font=f); d.text(((W - b[0] - b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=f, fill=c, stroke_width=9, stroke_fill=(0, 0, 0))
fx.put(o, fx.pill("SO CLOSE...", 62, fx.YELLOW, (0, 0, 0)), W / 2, 1300)
os.makedirs(os.path.join(H_, "final"), exist_ok=True)
for p in ("1218-01_thumb.jpg", "final/1218-01_thumb.jpg"): o.convert("RGB").save(os.path.join(H_, p), quality=93)
print("OK")

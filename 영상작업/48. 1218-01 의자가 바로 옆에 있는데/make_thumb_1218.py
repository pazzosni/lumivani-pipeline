# -*- coding: utf-8 -*-
"""1218-01 썸네일 v4 — x4 2.0초(Attempt 3: 뒷모습으로 뛰어올라 냉장고 위 빨간 통 옆에 매달림) + 구석 의자 노란 빛 테두리 + 의자 말풍선 "I'm RIGHT HERE."
루미가 위쪽(y 80~1200)이라 제목은 아래 바닥 쪽으로, 인스타 격자 240~1680 안"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
import icon_fx as fx
sys.argv = sys.argv[:1]
import build_1218 as B
H_ = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; T = 2.0
src = os.path.join(H_, "_build", "thumb_src.png")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(T), "-i", os.path.join(H_, "1218-01_x4.mp4"), "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos", src], check=True)
o = Image.open(src).convert("RGBA")
g = Image.new("L", (1, H)); [g.putpixel((0, y), int(185 * max(0, (y - 1180) / 740))) for y in range(H)]       # 위쪽만 어둡게(글자 읽히게)
s = Image.new("RGBA", (W, H), (0, 0, 0, 255)); s.putalpha(g.resize((W, H))); o.alpha_composite(s)

# 구석 의자 모양(_build/geo/x4_grid.png 에서 잼) → 노란 테두리 + 빛 번짐
m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
d.rounded_rectangle((62, 962, 237, 998), radius=10, fill=255)                         # 등받이 윗판
d.rectangle((75, 995, 88, 1152), fill=255); d.rectangle((216, 995, 229, 1152), fill=255)    # 등받이 기둥
for x in (105, 134, 163, 191): d.rectangle((x, 995, x + 7, 1150), fill=255)           # 등받이 살
d.rectangle((75, 1148, 283, 1180), fill=255)                                          # 좌판
d.polygon([(104, 1178), (124, 1178), (112, 1352), (97, 1352)], fill=255); d.polygon([(255, 1178), (276, 1178), (287, 1340), (270, 1340)], fill=255)   # 앞다리
d.polygon([(76, 1178), (92, 1178), (80, 1325), (65, 1325)], fill=255); d.rectangle((222, 1178, 236, 1315), fill=255)                         # 뒷다리
d.rectangle((85, 1229, 265, 1240), fill=255)                                          # 다리 가로대
m = np.asarray(m) > 127
ring = nd.binary_dilation(m, iterations=9) & ~nd.binary_dilation(m, iterations=2)
line = np.asarray(Image.fromarray((ring * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255
glow = np.asarray(Image.fromarray((nd.binary_dilation(m, iterations=10) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24))).astype(float) / 255
al = np.clip(np.maximum(np.clip(glow * 1.2, 0, 1) * (1 - m * .8), line), 0, 1)
col = np.zeros((H, W, 3)); col[:] = (255, 205, 30); col[line > .35] = (255, 240, 130)
o.alpha_composite(Image.fromarray(np.dstack([col, al * 255]).astype(np.uint8)))

# 의자 말풍선 — 의자 위, 꼬리는 등받이로
im, tipl, _ = B.bubble(250, 190, (150, 952), 170, 795, B.words(["I'm", ("RIGHT", B.RED), "HERE."], 46))
o.alpha_composite(im, (int(150 - tipl[0]), int(952 - tipl[1])))

d = ImageDraw.Draw(o)
for t, y, c in (("THE CHAIR WAS", 1420, (255, 255, 255)), ("RIGHT THERE", 1538, (255, 214, 0))):
    z = 124; f = ImageFont.truetype(fx.XB, z)
    while f.getlength(t) > W - 90: z -= 2; f = ImageFont.truetype(fx.XB, z)
    b = d.textbbox((0, 0), t, font=f); d.text(((W - b[0] - b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=f, fill=c, stroke_width=9, stroke_fill=(0, 0, 0))
fx.put(o, fx.pill("SO CLOSE...", 62, fx.YELLOW, (0, 0, 0)), W / 2, 1300)
os.makedirs(os.path.join(H_, "final"), exist_ok=True)
for p in ("1218-01_thumb.jpg", "final/1218-01_thumb.jpg"): o.convert("RGB").save(os.path.join(H_, p), quality=93)
print("OK")

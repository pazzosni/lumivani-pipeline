# -*- coding: utf-8 -*-
"""1211-01 썸네일 — 마지막 장면(이빨 달린 QR 상자 vs 놀란 루미). 글자는 인스타 격자에서 안 잘리는 240~1680 안"""
import os
from PIL import Image, ImageDraw, ImageFont
import icon_fx as fx
H_ = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920
im = Image.open(os.path.join(H_, "1211-01_k2.jpg")).convert("RGB"); k = H / im.height * 1.03
im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x = (im.width - W) // 2
o = im.crop((x, 0, x + W, H)).convert("RGBA")
g = Image.new("L", (1, H)); [g.putpixel((0, y), int(190 * max(0, 1 - y / 640))) for y in range(H)]
s = Image.new("RGBA", (W, H), (0, 0, 0, 255)); s.putalpha(g.resize((W, H))); o.alpha_composite(s)
d = ImageDraw.Draw(o); fx.put(o, fx.pill("SECURITY ALERT", 46, fx.RED), W / 2, 285)
for t, y, c in (("DON'T SCAN THAT QR!", 400, (255, 255, 255)), ("THE BOX BITES BACK", 512, (255, 214, 0))):
    z = 116; f = ImageFont.truetype(fx.XB, z)
    while f.getlength(t) > W - 90: z -= 2; f = ImageFont.truetype(fx.XB, z)
    b = d.textbbox((0, 0), t, font=f); d.text(((W - b[0] - b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=f, fill=c, stroke_width=9, stroke_fill=(0, 0, 0))
fx.put(o, fx.pill("DO THESE 3 THINGS!", 58, fx.YELLOW, (0, 0, 0)), W / 2, 1600)
for p in ("1211-01_thumb.jpg", "final/1211-01_thumb.jpg"): o.convert("RGB").save(os.path.join(H_, p), quality=93)

# -*- coding: utf-8 -*-
"""1221-01 썸네일 — k1(빨간 휴대폰 옆에서 금화를 신발상자에 넣는 걱정스러운 루미). 글자는 인스타 격자에서 안 잘리는 240~1680 안"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import icon_fx as fx
H_ = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920
im = Image.open(os.path.join(H_, "1221-01_k1.png")).convert("RGB"); k = H / im.height * 1.03
im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x = (im.width - W) // 2
D = 225                                      # 글자가 눈을 가리지 않게 그림을 아래로 내리고, 빈 위쪽은 천장을 뒤집어 흐리게 채움
c = im.crop((x, 0, x + W, H)); o = Image.new("RGB", (W, H)); o.paste(c.crop((0, 0, W, D)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(8)), (0, 0)); o.paste(c, (0, D)); o = o.convert("RGBA")
g = Image.new("L", (1, H)); [g.putpixel((0, y), int(190 * max(0, 1 - y / 640))) for y in range(H)]
s = Image.new("RGBA", (W, H), (0, 0, 0, 255)); s.putalpha(g.resize((W, H))); o.alpha_composite(s)
d = ImageDraw.Draw(o); fx.put(o, fx.pill("SECURITY ALERT", 46, fx.RED), W / 2, 285)
for t, y, c in (("CASH IN A SHOEBOX?", 400, (255, 255, 255)), ("IT'S A SCAM!", 512, (255, 214, 0))):
    z = 116; f = ImageFont.truetype(fx.XB, z)
    while f.getlength(t) > W - 90: z -= 2; f = ImageFont.truetype(fx.XB, z)
    b = d.textbbox((0, 0), t, font=f); d.text(((W - b[0] - b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=f, fill=c, stroke_width=9, stroke_fill=(0, 0, 0))
fx.put(o, fx.pill("3 THINGS TO KNOW", 58, fx.YELLOW, (0, 0, 0)), W / 2, 1600)
os.makedirs(os.path.join(H_, "final"), exist_ok=True)
for p in ("1221-01_thumb.jpg", "final/1221-01_thumb.jpg"): o.convert("RGB").save(os.path.join(H_, p), quality=93)

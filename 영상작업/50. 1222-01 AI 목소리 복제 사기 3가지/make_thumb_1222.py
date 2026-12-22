# -*- coding: utf-8 -*-
"""1222-01 썸네일 v2 — o2(회사에서 전화 받으며 지갑에서 카드를 꺼내는 루미, 훅 v2와 같은 장면). v1은 k1(집)·final\이전_v1. 글자는 인스타 격자에서 안 잘리는 240~1680 안"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import icon_fx as fx
H_ = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920
im = Image.open(os.path.join(H_, "1222-01_o2.png")).convert("RGB"); k = H / im.height * 1.03
im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x = (im.width - W) // 2
D = 60                                      # 글자가 눈을 가리지 않게 그림을 아래로 내리고, 빈 위쪽은 위쪽을 뒤집어 흐리게 채움
c = im.crop((x, 0, x + W, H)); o = Image.new("RGB", (W, H)); o.paste(c.crop((0, 0, W, D)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(10)), (0, 0)); o.paste(c, (0, D)); o = o.convert("RGBA")
g = Image.new("L", (1, H)); [g.putpixel((0, y), int(200 * max(0, 1 - y / 760))) for y in range(H)]
s = Image.new("RGBA", (W, H), (0, 0, 0, 255)); s.putalpha(g.resize((W, H))); o.alpha_composite(s)
d = ImageDraw.Draw(o); fx.put(o, fx.pill("SECURITY ALERT", 46, fx.RED), W / 2, 285)
for t, y, c in (("FAMILY ON THE PHONE?", 400, (255, 255, 255)), ("IT COULD BE AI!", 515, (255, 214, 0))):
    z = 116; f = ImageFont.truetype(fx.XB, z)
    while f.getlength(t) > W - 90: z -= 2; f = ImageFont.truetype(fx.XB, z)
    b = d.textbbox((0, 0), t, font=f); d.text(((W - b[0] - b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=f, fill=c, stroke_width=9, stroke_fill=(0, 0, 0))
fx.put(o, fx.pill("SCAM CALL", 44, fx.RED), 250, 1010)
fx.put(o, fx.pill("3 THINGS TO KNOW", 58, fx.YELLOW, (0, 0, 0)), W / 2, 1565)
os.makedirs(os.path.join(H_, "final"), exist_ok=True)
for p in ("1222-01_thumb.jpg", "final/1222-01_thumb.jpg"): o.convert("RGB").save(os.path.join(H_, p), quality=93)

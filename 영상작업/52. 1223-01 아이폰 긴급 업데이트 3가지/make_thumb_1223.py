# -*- coding: utf-8 -*-
"""1223-01 썸네일 v2 — 해커 눈 + 겁먹은 루미 얼굴을 위쪽에 크게, 글자는 아래쪽에 모음. 인스타 격자(3:4)에서 안 잘리는 240~1680 안. 사용: run.py make_thumb_1223.py [그림.png 내림px 출력.jpg]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import icon_fx as fx
H_ = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; RED, YEL = (226, 20, 24), (255, 214, 0)
A = sys.argv[1:]; SRC = A[0] if A else "1223-01_k2.png"; DY = int(A[1]) if len(A) > 1 else 118
im = Image.open(os.path.join(H_, SRC)).convert("RGB"); k = W / im.width * 1.01; im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x = (im.width - W) // 2
o = Image.new("RGB", (W, H), (2, 0, 1)); o.paste(im.crop((x, 0, x + W, im.height)), (0, DY)); o = ImageEnhance.Contrast(ImageEnhance.Color(o).enhance(1.12)).enhance(1.08).convert("RGBA")
g = Image.new("L", (1, H), 0)
for y in range(H): g.putpixel((0, y), int(225 * min(1, max(0, (y - 1255) / 230))))         # 글자 뒤 어둡게
s = Image.new("RGBA", (W, H), (8, 0, 2, 255)); s.putalpha(g.resize((W, H))); o.alpha_composite(s)
g = Image.new("L", (1, H), 0)
for y in range(DY, DY + 125): g.putpixel((0, y), int(255 * (1 - (y - DY) / 125)))      # 후드 윗부분이 뚝 잘려 보이지 않게
s = Image.new("RGBA", (W, H), (2, 0, 1, 255)); s.putalpha(g.resize((W, H))); o.alpha_composite(s)
d = ImageDraw.Draw(o)
def fit(t, z, w):
    f = ImageFont.truetype(fx.XB, z)
    while f.getlength(t) > w: z -= 2; f = ImageFont.truetype(fx.XB, z)
    return f
def line(t, y, z, c, sw=12, w=W - 80): d.text((W / 2, y), t, font=fit(t, z, w), fill=c, anchor="mm", stroke_width=sw, stroke_fill=(0, 0, 0))
d.rectangle((0, 240, W, 378), fill=RED); d.rectangle((0, 240, W, 249), fill="white"); d.rectangle((0, 369, W, 378), fill="white")
f = fit("SECURITY ALERT", 100, W - 210); tw = f.getlength("SECURITY ALERT"); x0 = (W - tw - 112) / 2
d.polygon([(x0 + 46, 262), (x0 + 94, 350), (x0 - 2, 350)], fill=YEL); fx.ctext(d, x0 + 46, 320, "!", ImageFont.truetype(fx.XB, 62), (20, 20, 20)); d.text((x0 + 112 + tw / 2, 309), "SECURITY ALERT", font=f, fill="white", anchor="mm")
line("HACKERS COULD", 1334, 118, (255, 255, 255), 13); line("GET IN!", 1452, 142, YEL, 15)
line("UPDATE YOUR iPHONE", 1552, 76, (255, 255, 255), 9)
d.rectangle((0, 1602, W, 1680), fill=YEL); d.text((W / 2, 1641), "DO THESE 3 THINGS!", font=fit("DO THESE 3 THINGS!", 66, W - 100), fill=(0, 0, 0), anchor="mm")
for p in (A[2:3] or ("1223-01_thumb.jpg", "final/1223-01_thumb.jpg")): o.convert("RGB").save(os.path.join(H_, p), quality=93)

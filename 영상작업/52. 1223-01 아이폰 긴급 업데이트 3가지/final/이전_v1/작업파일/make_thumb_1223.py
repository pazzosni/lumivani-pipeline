# -*- coding: utf-8 -*-
"""1223-01 썸네일 — 손이 터져 나온 순간(h2) + 화면 폭 속보 띠. 글자는 인스타 격자(3:4)에서 안 잘리는 240~1680 안. 사용: run.py make_thumb_1223.py [그림.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import icon_fx as fx
H_ = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; RED, YEL = (226, 20, 24), (255, 214, 0)
SRC = sys.argv[1] if len(sys.argv) > 1 else "1223-01_h2.png"; DY = 150                   # 위쪽 글자 자리만큼 그림을 내림
im = Image.open(os.path.join(H_, SRC)).convert("RGB"); k = H / im.height * 1.02; im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x = (im.width - W) // 2
o = Image.new("RGB", (W, H), (20, 8, 10)); o.paste(im.crop((x, 0, x + W, H)), (0, DY)); o = ImageEnhance.Contrast(ImageEnhance.Color(o).enhance(1.15)).enhance(1.08).convert("RGBA")
for a, b, m in ((0, 830, 235), (1920, 1330, 215)):                                      # 글자 뒤 어둡게
    g = Image.new("L", (1, H), 0)
    for y in range(H):
        q = (b - y) / (b - a) if a < b else (y - b) / (a - b); g.putpixel((0, y), int(m * min(1, max(0, q) * 1.5)))
    s = Image.new("RGBA", (W, H), (8, 0, 2, 255)); s.putalpha(g.resize((W, H))); o.alpha_composite(s)
d = ImageDraw.Draw(o)
def fit(t, z, w):
    f = ImageFont.truetype(fx.XB, z)
    while f.getlength(t) > w: z -= 2; f = ImageFont.truetype(fx.XB, z)
    return f
def line(t, y, z, c, sw=12, w=W - 80): d.text((W / 2, y), t, font=fit(t, z, w), fill=c, anchor="mm", stroke_width=sw, stroke_fill=(0, 0, 0))
d.rectangle((0, 240, W, 392), fill=RED); d.rectangle((0, 240, W, 250), fill="white"); d.rectangle((0, 382, W, 392), fill="white")
f = fit("SECURITY ALERT", 104, W - 210); tw = f.getlength("SECURITY ALERT"); x0 = (W - tw - 112) / 2
d.polygon([(x0 + 46, 268), (x0 + 94, 356), (x0 - 2, 356)], fill=YEL); fx.ctext(d, x0 + 46, 326, "!", ImageFont.truetype(fx.XB, 62), (20, 20, 20)); d.text((x0 + 112 + tw / 2, 316), "SECURITY ALERT", font=f, fill="white", anchor="mm")
line("HACKERS COULD", 480, 132, (255, 255, 255)); line("GET IN!", 632, 190, YEL, 15)
line("UPDATE YOUR iPHONE", 1495, 104, (255, 255, 255))
d.rectangle((0, 1572, W, 1680), fill=YEL); d.text((W / 2, 1626), "DO THESE 3 THINGS!", font=fit("DO THESE 3 THINGS!", 84, W - 100), fill=(0, 0, 0), anchor="mm")
for p in ("1223-01_thumb.jpg", "final/1223-01_thumb.jpg"): o.convert("RGB").save(os.path.join(H_, p), quality=93)

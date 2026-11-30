# -*- coding: utf-8 -*-
"""make_thumb_1125.py — 1125-01 썸네일(1080x1920). 규칙: claude/LUMIVANI_썸네일_규칙_1112.md
큰 글자 2줄(상단 제목과 같은 문장, 둘째 줄 노랑) + 영상 첫 장면(s1c: 검은 연기 손이 방패에 막힘, 루미 엄지척)
사용법: python3 make_thumb_1125.py
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
sys.path.insert(0, UP); from wm_clean import clean
EP = "1125-01"; W, H = 1080, 1920
LINES = [("HOW TO STOP", (255, 255, 255)), ("ACCOUNT THIEVES", (255, 214, 0))]
SAFE_TOP, TEXT_H = 240, 330
im = clean(Image.open(os.path.join(UP, "22. 1112-01 온라인 쇼핑 계정 지키는 3가지", "1112-01_s1c.jpg")).convert("RGB"))
im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
area_h = H - (SAFE_TOP + TEXT_H); Z = 1.15
big = im.resize((int(im.width * Z), int(im.height * Z)), Image.LANCZOS); x0 = (big.width - W) // 2
y0 = int(min(max(big.height * 0.47 - area_h / 2, 0), big.height - area_h))
out = Image.new("RGB", (W, H), (0, 0, 0)); out.paste(big.crop((x0, y0, x0 + W, y0 + area_h)), (0, SAFE_TOP + TEXT_H))
d = ImageDraw.Draw(out); fp = os.path.join(UP, "fonts", "Inter-ExtraBold.otf")
size = 110; f = ImageFont.truetype(fp, size)
while max(f.getlength(t) for t, _ in LINES) > W - 70: size -= 2; f = ImageFont.truetype(fp, size)
lh = int(size * 1.22); y = SAFE_TOP + (TEXT_H - lh * len(LINES)) / 2
for t, col in LINES: d.text(((W - f.getlength(t)) / 2, y), t, font=f, fill=col); y += lh
o = os.path.join(HERE, "final", f"{EP}_thumb.jpg"); out.save(o, quality=93); print("OK", o, size)

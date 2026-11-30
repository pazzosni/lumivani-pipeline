# -*- coding: utf-8 -*-
"""make_thumb_1126.py — 1126-01 썸네일(1080x1920). 규칙: claude/LUMIVANI_썸네일_규칙_1112.md
큰 글자 2줄(상단 제목과 같은 문장, 둘째 줄 노랑) + 영상 첫 장면(라운드 1: A | B 좌우 나눔) + 가운데 빨간 "?"
사용법: python3 make_thumb_1126.py
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
sys.path.insert(0, UP); sys.path.insert(0, os.path.join(UP, "29. 1124-01 바니 잔소리 쇼핑 계정 3가지"))
from wm_clean import clean
import make_demos as MD
EP = "1126-01"; W, H = 1080, 1920
LINES = [("WHICH CAT", (255, 255, 255)), ("GETS HACKED?", (255, 214, 0))]
SAFE_TOP, TEXT_H = 240, 330
P22 = os.path.join(UP, "22. 1112-01 온라인 쇼핑 계정 지키는 3가지")
area_h = H - (SAFE_TOP + TEXT_H); PW = 537
def pane(n, cx=0.56, cy=0.52, z=1.0):
    im = clean(Image.open(os.path.join(P22, f"1112-01_{n}.jpg")).convert("RGB")); im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
    ch = 1421 / z * area_h / 1090; cw = ch * PW / area_h
    x0 = min(max(cx * im.width - cw / 2, 0), im.width - cw); y0 = min(max(cy * im.height - ch / 2, 0), im.height - ch)
    return im.resize((PW, area_h), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
out = Image.new("RGB", (W, H), (0, 0, 0))
area = Image.new("RGBA", (W, area_h), (255, 255, 255, 255))
area.paste(pane("s2a"), (0, 0)); area.paste(pane("s2b"), (PW + 6, 0))
MD.tag(area, "A", PW / 2, 150, (30, 30, 30), size=100); MD.tag(area, "B", PW + 6 + PW / 2, 150, (30, 30, 30), size=100)
MD.tag(area, "?", W / 2, area_h * 0.30, MD.RED, size=180)
out.paste(area.convert("RGB"), (0, SAFE_TOP + TEXT_H))
d = ImageDraw.Draw(out); fp = os.path.join(UP, "fonts", "Inter-ExtraBold.otf")
size = 120; f = ImageFont.truetype(fp, size)
while max(f.getlength(t) for t, _ in LINES) > W - 70: size -= 2; f = ImageFont.truetype(fp, size)
lh = int(size * 1.22); y = SAFE_TOP + (TEXT_H - lh * len(LINES)) / 2
for t, col in LINES: d.text(((W - f.getlength(t)) / 2, y), t, font=f, fill=col); y += lh
o = os.path.join(HERE, "final", f"{EP}_thumb.jpg"); out.save(o, quality=93); print("OK", o, size)

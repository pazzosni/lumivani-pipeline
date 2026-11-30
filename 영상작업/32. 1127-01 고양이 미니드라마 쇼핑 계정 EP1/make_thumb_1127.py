# -*- coding: utf-8 -*-
"""make_thumb_1127.py — 1127-01 썸네일(1080x1920). 규칙: claude/LUMIVANI_썸네일_규칙_1112.md
큰 글자 2줄(둘째 줄 노랑) + 영상 첫 장면(Seedance d6 0.6초: 루미가 낚싯바늘 달린 할인 봉투를 누르려는 순간) + EP.1 표시
사용법: python3 make_thumb_1127.py
"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
P29 = os.path.join(UP, "29. 1124-01 바니 잔소리 쇼핑 계정 3가지"); sys.path.insert(0, P29); sys.path.insert(0, UP)
import make_demos as MD
EP = "1127-01"; W, H = 1080, 1920
LINES = [("BLACK FRIDAY", (255, 255, 255)), ("HE TOOK THE BAIT", (255, 214, 0))]
SAFE_TOP, TEXT_H = 240, 330
src = os.path.join(HERE, "_build", "thumb_src.png")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.6", "-i", os.path.join(P29, "Seedance_클립", "d6_돌진훅_seedance_clean.mp4"),
                "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos", src], check=True)
im = Image.open(src).convert("RGB"); area_h = H - (SAFE_TOP + TEXT_H); Z = 1.25
big = im.resize((int(W * Z), int(H * Z)), Image.LANCZOS); x0 = int(big.width * 0.42 - W / 2); x0 = max(0, min(x0, big.width - W))
y0 = int(min(max(big.height * 0.50 - area_h / 2, 0), big.height - area_h))
out = Image.new("RGB", (W, H), (0, 0, 0)); out.paste(big.crop((x0, y0, x0 + W, y0 + area_h)), (0, SAFE_TOP + TEXT_H))
o = out.convert("RGBA"); MD.tag(o, "EP.1", 140, SAFE_TOP + TEXT_H + 110, (20, 20, 20), size=64); out = o.convert("RGB")
d = ImageDraw.Draw(out); fp = os.path.join(UP, "fonts", "Inter-ExtraBold.otf")
size = 120; f = ImageFont.truetype(fp, size)
while max(f.getlength(t) for t, _ in LINES) > W - 70: size -= 2; f = ImageFont.truetype(fp, size)
lh = int(size * 1.22); y = SAFE_TOP + (TEXT_H - lh * len(LINES)) / 2
for t, col in LINES: d.text(((W - f.getlength(t)) / 2, y), t, font=f, fill=col); y += lh
p = os.path.join(HERE, "final", f"{EP}_thumb.jpg"); out.save(p, quality=93); print("OK", p, size)

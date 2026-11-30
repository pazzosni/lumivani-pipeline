# -*- coding: utf-8 -*-
"""make_thumb_1124.py — 1124-01 썸네일(1080x1920). 규칙: claude/LUMIVANI_썸네일_규칙_1112.md
큰 글자 2줄(한 줄 노랑, 상단 제목과 같은 문장) + 가장 센 장면(Seedance 꽁트 훅의 '퉁' 순간) 크게. 반짝이 표시 지운 클립 사용
사용법: python3 make_thumb_1124.py [초(기본 2.95)] [세로 중심(기본 0.42)]
"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import make_demos as MD
EP = "1124-01"; W, H = 1080, 1920
LINES = [("SAME PASSWORD", (255, 255, 255)), ("EVERYWHERE?", (255, 214, 0))]
SAFE_TOP, TEXT_H = 240, 330
T = float(sys.argv[1]) if len(sys.argv) > 1 else 2.95
CY = float(sys.argv[2]) if len(sys.argv) > 2 else 0.42
clip = os.path.join(HERE, "Seedance_클립", "d4_꽁트훅_seedance_clean.mp4")
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(T), "-i", clip, "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
im = Image.frombytes("RGB", (W, H), raw)
out = Image.new("RGB", (W, H), (0, 0, 0))
area_h = H - (SAFE_TOP + TEXT_H); Z = 1.12
big = im.resize((int(W * Z), int(H * Z)), Image.LANCZOS); x0 = (big.width - W) // 2
y0 = int(min(max(big.height * CY - area_h / 2, 0), big.height - area_h))
pic = big.crop((x0, y0, x0 + W, y0 + area_h)).convert("RGBA")
MD.tag(pic, "BONK!", 800, 260, MD.RED, size=120, rot=12)
out.paste(pic.convert("RGB"), (0, SAFE_TOP + TEXT_H))
d = ImageDraw.Draw(out); fp = os.path.join(UP, "fonts", "Inter-ExtraBold.otf")
size = 104; f = ImageFont.truetype(fp, size)
while max(f.getlength(t) for t, _ in LINES) > W - 70: size -= 2; f = ImageFont.truetype(fp, size)
lh = int(size * 1.22); y = SAFE_TOP + (TEXT_H - lh * len(LINES)) / 2
for t, col in LINES: d.text(((W - f.getlength(t)) / 2, y), t, font=f, fill=col); y += lh
o = os.path.join(HERE, "final", f"{EP}_thumb.jpg"); out.save(o, quality=93); print("OK", o, size)

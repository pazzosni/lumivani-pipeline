# -*- coding: utf-8 -*-
"""make_thumb_1202.py — 1202-01 빵낚시 풍덩 부부꽁트 썸네일(1080x1920). 규칙: claude/LUMIVANI_썸네일_규칙_1112.md
2026-12-02 사용자 요청: 클릭 유도되게 웃긴 부분을 넣기 → 위아래 2칸 비교
 위: 빵 훔쳐 먹고 수염에 빵가루 묻은 채 순진한 척(11.4초) / 아래: 5초 뒤 물에 빠져 흠뻑 젖은 루미(16.4초) + '5 SECONDS LATER' 표시
사용법: python3 make_thumb_1202.py
"""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
EP = "1202-01"; W, H = 1080, 1920
LINES = [("HE ATE THE BAIT...", (255, 255, 255)), ("INSTANT KARMA", (255, 214, 0))]
SAFE_TOP, TEXT_H = 240, 330
PANELS = [("11.4", 0.12, None), ("16.4", 0.19, "5 SECONDS LATER")]   # (초, 자르기 시작 높이 비율, 표시)
CROP_H = 900   # 원본에서 잘라 올 높이 → 칸 높이에 맞춰 줄이고, 양옆은 같은 그림을 흐리게 채움
WORK = os.path.join(HERE, "preview", "thumbwork"); os.makedirs(WORK, exist_ok=True)
FB = os.path.join(UP, "fonts", "Inter-ExtraBold.otf")
area_y = SAFE_TOP + TEXT_H; ph = (H - area_y) // 2
out = Image.new("RGB", (W, H), (0, 0, 0))
for i, (t, top, label) in enumerate(PANELS):
    src = os.path.join(WORK, f"thumb_src_{t}.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", t, "-i", os.path.join(HERE, "final", f"{EP}_final.mp4"),
                    "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos", src], check=True)
    im = Image.open(src).convert("RGB"); y0 = int(H * top)
    part = im.crop((0, y0, W, y0 + CROP_H)); fw = int(W * ph / CROP_H)
    bg = part.resize((W, int(CROP_H * W / W))).crop((0, (CROP_H - ph) // 2, W, (CROP_H - ph) // 2 + ph)).filter(ImageFilter.GaussianBlur(28))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (0, 0, 0)), 0.25)
    bg.paste(part.resize((fw, ph), Image.LANCZOS), ((W - fw) // 2, 0)); out.paste(bg, (0, area_y + i * ph))
d = ImageDraw.Draw(out)
d.rectangle((0, area_y + ph - 5, W, area_y + ph + 5), fill=(255, 255, 255))      # 두 칸 사이 흰 줄
lf = ImageFont.truetype(FB, 62); txt = PANELS[1][2]; tw = lf.getlength(txt)
bx, by = (W - tw) / 2 - 34, area_y + ph + 34
d.rounded_rectangle((bx, by, bx + tw + 68, by + 100), radius=22, fill=(20, 20, 20), outline=(255, 255, 255), width=4)
d.text((bx + 34, by + 14), txt, font=lf, fill=(255, 214, 0))
size = 150; f = ImageFont.truetype(FB, size)
while max(f.getlength(s) for s, _ in LINES) > W - 90: size -= 2; f = ImageFont.truetype(FB, size)
lh = int(size * 1.22); y = SAFE_TOP + (TEXT_H - lh * len(LINES)) / 2
for s, col in LINES: d.text(((W - f.getlength(s)) / 2, y), s, font=f, fill=col); y += lh
p = os.path.join(HERE, "final", f"{EP}_thumb.jpg"); out.save(p, quality=93); print("OK", p, size)

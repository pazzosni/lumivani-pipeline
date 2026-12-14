# make_thumb_1214.py — 1214-01 썸네일 (1080×1920, 글자·얼굴은 가운데 1080×1440 안)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
SRC = "/mnt/user-data/uploads/LUMIVANI/영상작업/fonts/Inter-ExtraBold.otf"
fr = Image.open(sys.argv[1]).convert("RGB"); out = Image.new("RGB", (1080, 1920), (0, 0, 0))
OFF = 400; out.paste(fr.crop((0, 0, 1080, 1920 - OFF)), (0, OFF))
# 그림 위쪽 경계를 검정으로 부드럽게
g = Image.new("L", (1080, 260)); gd = ImageDraw.Draw(g)
for y in range(260): gd.line([(0, y), (1080, y)], fill=int(255 * (1 - y / 260) ** 1.6))
out.paste((0, 0, 0), (0, OFF, 1080, OFF + 260), g)
d = ImageDraw.Draw(out)
def fit(t, maxw, s):
    while ImageFont.truetype(SRC, s).getlength(t) > maxw: s -= 2
    return ImageFont.truetype(SRC, s)
# SECURITY ALERT 라벨
f = ImageFont.truetype(SRC, 46); t = "SECURITY ALERT"; w = f.getlength(t)
d.rounded_rectangle((540 - w / 2 - 30, 262, 540 + w / 2 + 30, 336), radius=14, fill=(226, 40, 40)); d.text((540, 300), t, font=f, fill="white", anchor="mm")
for txt, y, col, s in [("HOLIDAY JOB APPLICATION?", 420, (255, 255, 255), 84), ("THE SCREEN ATE HIS CARDS", 530, (255, 214, 40), 96)]:
    f = fit(txt, 1000, s); d.text((540, y), txt, font=f, fill=col, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
out.save(sys.argv[2], quality=92)

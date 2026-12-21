# 얼굴 비교판: 캐릭터시트 얼굴 vs 채택 클립 얼굴 → 1218-01_얼굴비교_v5.jpg
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
S = r"H:\LUMIVANI\영상작업\캐릭터시트"
F = ImageFont.truetype(r"C:\Windows\Fonts\malgun.ttf", 22)
def frame(c, t):
    p = f"_build/fb/{c}_{t}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", f"1218-01_{c}.mp4", "-frames:v", "1", "-vf", "scale=360:640", p])
    return Image.open(p)
LUMI = [("시트", Image.open(S + r"\LUMIVANI_lumi_sheet.png").crop((130, 360, 580, 810))),
        ("a1 발견", frame("a1", 1.0).crop((75, 220, 185, 330))),
        ("a2 Attempt1", frame("a2", 1.6).crop((60, 235, 180, 355))),
        ("c1 누운 루미", frame("c1", 1.5).crop((15, 450, 135, 570))),
        ("c5 따라봄", frame("c5", 4.5).crop((25, 410, 155, 540))),
        ("g 일어남", frame("g", 1.0).crop((150, 225, 290, 365))),
        ("h 마지막", frame("h", float(sys.argv[1])).crop(tuple(map(int, sys.argv[2].split(",")))))]
BANI = [("시트", Image.open(S + r"\LUMIVANI_bani_sheet.png").crop((100, 540, 650, 1090))),
        ("c1 한숨", frame("c1", 1.5).crop((140, 215, 260, 335))),
        ("c2 의자 끌기", frame("c2", 4.6).crop((225, 250, 345, 370))),
        ("c4 통 안음", frame("c4", 4.6).crop((130, 110, 250, 230))),
        ("c5 나감", frame("c5", 2.0).crop((150, 200, 270, 320)))]
W = 220; out = Image.new("RGB", (W * 7, 2 * (W + 40) + 50), "white"); d = ImageDraw.Draw(out)
d.text((10, 10), "1218-01 v5 얼굴 비교 — 왼쪽 = 캐릭터시트, 나머지 = 채택 클립", fill="black", font=F)
for r, row in enumerate([LUMI, BANI]):
    for i, (lab, im) in enumerate(row):
        y = 50 + r * (W + 40); out.paste(im.convert("RGB").resize((W, W)), (i * W, y)); d.text((i * W + 6, y + W + 6), lab, fill="black", font=F)
out.save("1218-01_얼굴비교_v5.jpg", quality=92); print("ok")

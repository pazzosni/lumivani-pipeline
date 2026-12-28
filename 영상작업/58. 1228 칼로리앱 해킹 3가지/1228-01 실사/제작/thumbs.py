# -*- coding: utf-8 -*-
"""썸네일 2장: run.py thumbs.py"""
import sys; sys.argv = ["x", "none"]
import subprocess, os, io
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build.py"), encoding="utf-8").read().split("m = sys.argv[1]")[0]; exec(compile(src, "build.py", "exec"))
im = Image.fromarray(frames("h2")[24]); w, h = 720 / 1.12, 1280 / 1.12; im = im.resize((W, H), Image.LANCZOS, ((720 - w) * .62, (1280 - h) * .42, (720 - w) * .62 + w, (1280 - h) * .42 + h)).filter(ImageFilter.UnsharpMask(1.6, 60, 2)).point(lambda v: min(255, int(v * 1.12 + 4)))
d = ImageDraw.Draw(im)                                                    # 1228-01: 방송 뉴스 아래 띠 모양
d.rectangle([0, 1120, 660, 1216], RED); d.polygon([(48, 1196), (88, 1136), (128, 1196)], WHITE); d.rectangle([84, 1156, 92, 1176], RED); d.rectangle([84, 1181, 92, 1188], RED); d.text((152, 1170), "SECURITY ALERT", WHITE, nf(72), "lm")
d.rectangle([0, 1216, W, 1546], WHITE); d.text((48, 1312), "YOUR WEIGHT", INK, nf(nfit("YOUR WEIGHT", 984, 190)), "lm"); d.text((48, 1464), "IN A HACKER’S HANDS?", RED, nf(nfit("IN A HACKER’S HANDS?", 984, 150)), "lm")
d.rectangle([0, 1546, W, 1660], NAVY); d.rectangle([0, 1546, 14, 1660], RED); d.text((48, 1606), "CALORIE APP YAZIO HACKED", YEL, nf(nfit("CALORIE APP YAZIO HACKED", 984, 84)), "lm"); im.save(os.path.join(ROOT, "final", "1228-01_thumb.jpg"), quality=94)
r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "1.4", "-i", os.path.join(H_, "..", "..", "1228-02 그림체", "제작", "_build", "v.mp4"), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout
b = Image.open(io.BytesIO(r)).convert("RGB"); d = ImageDraw.Draw(b); d.rounded_rectangle([50, 1440, 1030, 1690], 40, (20, 26, 51)); ct(d, 540, 1512, "YAZIO APP HACKED", fit("YAZIO APP HACKED", 900, 110), (255, 201, 51)); ct(d, 540, 1622, "26.5 MILLION USERS", fit("26.5 MILLION USERS", 900, 84)); 0 and b.save(os.path.join(H_, "..", "..", "1228-02 그림체", "final", "1228-02_thumb.jpg"), quality=94)
o = Image.new("RGB", (1080, 960)); o.paste(im.resize((540, 960)), (0, 0)); o.paste(b.resize((540, 960)), (540, 0)); o.save(os.path.join(H_, "preview", "th.jpg"))

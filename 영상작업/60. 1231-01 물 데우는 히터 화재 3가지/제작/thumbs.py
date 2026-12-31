# -*- coding: utf-8 -*-
"""썸네일: run.py thumbs.py [h2 프레임 번호]"""
import sys; K = int(sys.argv[1]) if len(sys.argv) > 1 else 12; sys.argv = ["x", "none"]
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build.py"), encoding="utf-8").read().split("m = sys.argv[1]")[0]; exec(compile(src, "build.py", "exec"))
im = Image.open(os.path.join(H_, "그림", "th.png")).convert("RGB"); sw, sh = im.size; w, h = sw / 1.04, sw / 1.04 * 16 / 9; x, y = (sw - w) * .8, 0; im = im.resize((W, H), Image.LANCZOS, (x, y, x + w, y + h)).filter(ImageFilter.UnsharpMask(1.6, 60, 2)).point(lambda v: min(255, int(v * 1.1 + 3)))
d = ImageDraw.Draw(im)
d.rectangle([0, 1040, 530, 1136], RED); d.polygon([(48, 1116), (88, 1056), (128, 1116)], WHITE); d.rectangle([84, 1076, 92, 1096], RED); d.rectangle([84, 1101, 92, 1108], RED); d.text((152, 1090), "MUST KNOW", WHITE, nf(72), "lm")
A, B, C = "BUCKET HEATER?", "HOME ON FIRE!", "DO THESE 3 THINGS!"
d.rectangle([0, 1136, W, 1546], WHITE); d.text((48, 1240), A, INK, nf(nfit(A, 984, 190)), "lm"); d.text((48, 1436), B, RED, nf(nfit(B, 984, 230)), "lm")
d.rectangle([0, 1546, W, 1690], NAVY); d.rectangle([0, 1546, 14, 1690], RED); d.text((48, 1620), C, YEL, nf(nfit(C, 984, 120)), "lm"); im.save(os.path.join(ROOT, "final", "1231-01_thumb.jpg"), quality=94)
im.resize((405, 720)).save(os.path.join(H_, "preview", "th.jpg"))

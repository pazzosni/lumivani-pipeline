# -*- coding: utf-8 -*-
"""2편 썸네일 1080x1920 (3:4 로 잘려도 y 240~1680 안에 글자·얼굴이 다 보임).  run.py thumb.py"""
import build as b
from build import *
fr = new(); im = Image.open(os.path.join(H_, "1224-02_h2.png")).convert("RGBA"); k = 1.55; ImageDraw.Draw(im).ellipse([424, 422, 449, 431], (128, 34, 40, 255)); im = im.resize((int(864 * k), int(1072 * k)), Image.LANCZOS)
fr.paste(im, (int(540 - 437 * k), int(655 - 370 * k))); redalert(fr, .2, 1.)
for x, y, r, bl in ((165, 500, 190, 0), (900, 480, 170, 0), (110, 800, 160, 0), (960, 790, 190, 0), (215, 1010, 120, 0), (890, 1040, 130, 0), (330, 440, 90, 0), (745, 425, 95, 0)): prop(fr, I3, "ball", x, y, r)
g = Image.new("RGBA", (W, 700)); g.putalpha(Image.fromarray((np.clip(np.linspace(-.2, 1.5, 700), 0, .94)[:, None] * 255 * np.ones((1, W))).astype(np.uint8))); fr.alpha_composite(g, (0, 1080)); fr.paste((0, 0, 0, 255), (0, 1779, W, H))
q = band(); fr.alpha_composite(grad(W, 200, (236, 34, 42), (236, 34, 42)), (0, 0)); fr.alpha_composite(q.crop((0, 60, W, BH + 14)), (0, 200))
def tape(txt, y, w, h, bg, fg, ang, s): im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(36, 0), (w, 0), (w - 36, h), (0, h)], bg); d.text((w / 2, h / 2), txt, fg, font(fitsize(txt, w - 110, s)), "mm"); put(fr, I3, txt, im, 540, y, 1., ang)
tape("CHECK YOUR TREE", 1285, 1010, 170, YEL, INK, -2.5, 150); tape("TONIGHT!", 1455, 800, 180, (255, 255, 255), (200, 8, 20), -2.5, 176); tape("MAGNET TOYS RECALLED", 1612, 1020, 116, RED, (255, 255, 255), 0, 90)
fr.convert("RGB").save(os.path.join(FIN, EP + "_thumb.jpg"), quality=94)

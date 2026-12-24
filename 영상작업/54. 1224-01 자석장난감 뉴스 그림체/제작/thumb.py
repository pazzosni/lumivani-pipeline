# -*- coding: utf-8 -*-
"""썸네일 1080x1920 (3:4 로 잘려도 y 240~1680 안에 글자·얼굴이 다 보임).  run.py thumb.py"""
import build as b
from build import *
fr = new(); M = look(1.12, 540, 900); bg(fr, M, "bg_studio"); redalert(fr, .2, 1.3)
o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
for i in range(18): a = i / 18 * 2 * pi; d.polygon([(720, 900), (720 + 1900 * cos(a - .07), 900 + 1900 * sin(a - .07)), (720 + 1900 * cos(a + .07), 900 + 1900 * sin(a + .07))], (255, 70, 60, 70))
fr.alpha_composite(o.filter(ImageFilter.GaussianBlur(6))); b.MO[:] = [3] * len(b.MO)
import people; people.BEAT["C"] = (1., 0.)
prop(fr, I3, "box", 760, 1010, 520); prop(fr, I3, "boxin", 760, 1010 - 190, 520); prop(fr, I3, "lid", 905, 620, 470, 28)
person(fr, I3, .5, "C", "C_stop", 408, 1150, 550, "wow", "talk", rot=-5, amp=0., mouth=3)
for x, y, r in ((640, 640, 150), (500, 470, 120), (790, 760, 120), (985, 800, 170), (590, 800, 90), (930, 470, 110), (110, 470, 130), (720, 480, 105)): prop(fr, I3, "ball", x, y, r)
g = grad(W, 560, (0, 0, 0), (0, 0, 0)).copy(); g.putalpha(Image.fromarray((np.clip(np.linspace(-.15, 1.4, 560), 0, .92)[:, None] * 255 * np.ones((1, W))).astype(np.uint8))); fr.alpha_composite(g, (0, 1180)); fr.alpha_composite(grad(W, 180, (0, 0, 0), (0, 0, 0)), (0, 1740)); 
q = band(); fr.alpha_composite(grad(W, 200, (236, 34, 42), (236, 34, 42)), (0, 0)); q2 = q.crop((0, 60, W, BH + 14)); fr.alpha_composite(q2, (0, 200))
for tx, y, s, c, w in (("CHECK YOUR TREE", 1336, 150, (255, 222, 40), 980), ("TONIGHT!", 1484, 160, (255, 222, 40), 980)): im = word(tx, fitsize(tx, w, s), c, 20); put(fr, I3, tx, im, 540, y)
im = grad(1000, 116, (236, 34, 42), (170, 6, 16), 14).copy(); ImageDraw.Draw(im).text((500, 58), "MAGNET TOYS RECALLED", (255, 255, 255), font(fitsize("MAGNET TOYS RECALLED", 940)), "mm"); put(fr, I3, "rc", im, 540, 1626)
fr.convert("RGB").save(os.path.join(FIN, EP + "_thumb.jpg"), quality=94)

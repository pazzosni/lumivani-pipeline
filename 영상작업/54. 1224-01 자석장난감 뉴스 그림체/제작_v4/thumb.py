# -*- coding: utf-8 -*-
"""v4 썸네일 1080x1920 (글자·얼굴·공은 y 240~1500, 오른쪽 아래와 맨 아래는 비움).  run.py thumb.py"""
import build as b
from build import *
import people; people.BEAT["C"] = (1., 0.)
fr = new(); M = look(1.12, 540, 900); bg(fr, M, "bg_studio"); redalert(fr, .2, 1.3)
o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
for i in range(18): a = i / 18 * 2 * pi; d.polygon([(740, 1130), (740 + 1900 * cos(a - .07), 1130 + 1900 * sin(a - .07)), (740 + 1900 * cos(a + .07), 1130 + 1900 * sin(a + .07))], (255, 70, 60, 70))
fr.alpha_composite(o.filter(ImageFilter.GaussianBlur(6))); b.MO[:] = [3] * len(b.MO)
prop(fr, I3, "box", 780, 1300, 480); prop(fr, I3, "boxin", 780, 1300 - 176, 480); prop(fr, I3, "lid", 945, 960, 400, 30)
person(fr, I3, .5, "C", "C_stop", 402, 1400, 540, "wow", "talk", rot=-5, amp=0., mouth=3)
for x, y, r in ((690, 990, 175), (800, 1110, 140), (610, 820, 120), (800, 800, 135), (965, 1130, 130), (985, 795, 100), (90, 800, 110)): prop(fr, I3, "ball", x, y, r)
g = grad(W, 420, (0, 0, 0), (0, 0, 0)).copy(); g.putalpha(Image.fromarray((np.linspace(0, .85, 420)[:, None] * 255 * np.ones((1, W))).astype(np.uint8))); fr.alpha_composite(g, (0, 1500))
fr.alpha_composite(grad(W, 200, (236, 34, 42), (236, 34, 42)), (0, 0)); fr.alpha_composite(band().crop((0, 60, W, BH + 14)), (0, 200))
A, Z = "LOOKS LIKE A TOY.", "CAN KILL FROM INSIDE."
fr.alpha_composite(grad(W, 332, (12, 10, 16), (12, 10, 16)), (0, 380)); fr.alpha_composite(grad(W, 164, (255, 230, 60), (255, 200, 10)), (0, 548))
d = ImageDraw.Draw(fr); d.text((540, 464), A, (255, 255, 255), font(fitsize(A, 1010, 150)), "mm"); d.text((540, 630), Z, (176, 0, 14), font(fitsize(Z, 1030, 150)), "mm")
im = fr.convert("RGB"); im.save(os.path.join(FIN, EP + "_thumb_v4.jpg"), quality=95)
S = Image.new("RGB", (1080 // 2 + 240, 960), (30, 30, 34)); S.paste(im.resize((540, 960), Image.LANCZOS), (0, 0)); S.paste(im.resize((200, 356), Image.LANCZOS), (560, 20)); S.paste(im.resize((120, 213), Image.LANCZOS), (560, 420)); S.save("preview/thumb.jpg", quality=92)

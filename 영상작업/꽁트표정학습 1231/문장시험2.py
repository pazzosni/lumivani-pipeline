# -*- coding: utf-8 -*-
import os, sys, shutil
sys.argv = [sys.argv[0], "--dry-run"]
sys.path.insert(0, r"H:\LUMIVANI\comfyui")
import gen
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = r"H:\AI\output\comedy_base_1231\2차"; os.makedirs(OUT, exist_ok=True)
gen.use_3d()
for k, v in gen.TXT.items():
    gen.TXT[k] = v.replace("photo-realistic real-world room", "photo-realistic real-world outdoor place").replace("the room and objects are", "the place and objects are")
gen.ensure_server(); jobs = gen.read_jobs(os.path.join(HERE, "문장시험2_프롬프트.txt")); rows = []
for j in jobs:
    row = []
    for s, lv, m in ((1231, 1.0, "fast"), (1232, 1.0, "fast"), (1231, 0.5, "fast")) + (((1231, 1.0, "quality"),) if j["cut"] in ("deadA", "noticeA") else ()):
        dst = os.path.join(OUT, "%s_s%d_L%02d_%s.png" % (j["cut"], s, lv * 10, m)); row.append((dst, "%s s%d L%.1f %s" % (j["cut"], s, lv, m)))
        if os.path.exists(dst): continue
        gen.CHARLORA = lv
        f, sec = gen.run(gen.build_edit(j["type"], j["scene"], s, m, 768, 1344, "lumivani/comedy_base/2_" + j["cut"]))
        shutil.copy2(f[0], dst); print(dst, "%.1f초" % sec, flush=True)
    rows.append(row)
for n in range(0, len(rows), 4):
    im = Image.new("RGB", (300 * 4 * 2, 545 * 2), "white"); d = ImageDraw.Draw(im)
    for r, row in enumerate(rows[n:n + 4]):
        for c, (p, t) in enumerate(row):
            x, y = (r % 2) * 1200 + c * 300, (r // 2) * 545
            im.paste(Image.open(p).convert("RGB").resize((300, 525)), (x, y + 20)); d.text((x + 6, y + 4), t, fill="black")
    im.save(os.path.join(OUT, "비교_%d.jpg" % (n // 4 + 1)), quality=88)

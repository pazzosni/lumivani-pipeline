# -*- coding: utf-8 -*-
"""꽁트 표정 기준 시험. 같은 시드로 LoRA 세기 0 / 0.7 / 1.0 을 뽑아 나란히 비교한다.
python -X utf8 기준시험.py            → 그림 뽑기 (5090이 비었을 때만)
python -X utf8 기준시험.py --dry-run  → 문장만 보기"""
import os, shutil, sys
sys.path.insert(0, r"H:\LUMIVANI\comfyui")
import gen
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = r"H:\AI\output\comedy_base_1231"
SEEDS = (1231, 1232); LEVELS = (0.0, 0.7, 1.0)
gen.use_3d()
# 공통문장_3d 는 방 안 기준이라 이 시험에서만 야외 문장으로 바꾼다 (원본 파일은 그대로)
for k, v in gen.TXT.items():
    gen.TXT[k] = v.replace("photo-realistic real-world room", "photo-realistic real-world outdoor place").replace("the room and objects are", "the place and objects are")
jobs = gen.read_jobs(os.path.join(HERE, "기준시험_프롬프트.txt"))
if "--dry-run" in sys.argv:
    for j in jobs: print(j["cut"], j["type"], "\n  ", gen.edit_prompt(j["type"], j["scene"]))
    sys.exit()
gen.ensure_server(); os.makedirs(OUT, exist_ok=True)
for j in jobs:
    row = []
    for s in SEEDS:
        for lv in LEVELS:
            dst = os.path.join(OUT, "%s_s%d_L%02d.png" % (j["cut"], s, lv * 10)); row.append((dst, s, lv))
            if os.path.exists(dst): continue
            gen.CHARLORA = lv
            files, sec = gen.run(gen.build_edit(j["type"], j["scene"], s, "fast", 768, 1344, "lumivani/comedy_base/" + j["cut"]))
            shutil.copy2(files[0], dst); print("완료 %s %.1f초" % (dst, sec), flush=True)
    im = Image.new("RGB", (384 * len(row), 700), "white"); d = ImageDraw.Draw(im)
    for i, (p, s, lv) in enumerate(row):
        im.paste(Image.open(p).convert("RGB").resize((384, 672)), (i * 384, 28)); d.text((i * 384 + 8, 8), "seed %d / LoRA %.1f" % (s, lv), fill="black")
    im.save(os.path.join(OUT, "비교_%s.jpg" % j["cut"]), quality=88)

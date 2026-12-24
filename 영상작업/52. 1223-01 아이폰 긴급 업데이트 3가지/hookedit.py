# -*- coding: utf-8 -*-
"""훅 v2 후보 한 장을 바탕으로 고치기: python hookedit.py 편집.txt 장수 [컷,컷] [lora세기]  줄: 새이름 | 바탕(후보_훅v2 안 파일명) | 문장"""
import sys, os, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "후보_훅v2"); A = sys.argv + [""] * 3; keep = set(A[3].split(",")) - {""}; st = float(A[4] or .6)
gen.use_3d(); gen.CHARLORA = st; gen.ensure_server()
for line in open(A[1], encoding="utf-8-sig"):
    if line.count("|") < 2 or line.startswith("#"): continue
    cut, base, p = [x.strip() for x in line.split("|", 2)]
    if keep and cut not in keep: continue
    up = gen.upload(os.path.join(OUT, base + ".png"))
    for i in range(int(A[2])):
        g = gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"] = up; g["positive"]["inputs"]["prompt"] = p + " Only one cat in the picture. Keep the pitch-black background and red light. No text, no logo."
        s = random.randrange(2**48); g["latent"]["inputs"].update(width=768, height=1344); g["sampler"]["inputs"]["seed"] = s; g["save"]["inputs"]["filename_prefix"] = "lumivani/1223-01/" + cut
        if st: gen.add_charlora(g, "lumi")
        try:
            for f in gen.run(g)[0]: d = gen.unused(OUT, cut, ".png"); shutil.copy2(f, d); print("완료", os.path.basename(d), "seed=%d" % s, "바탕", base, flush=True)
        except Exception as e: print("실패", cut, e, flush=True)

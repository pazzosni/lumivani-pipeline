# -*- coding: utf-8 -*-
"""그림 한 장만 참고해 고치기(캐릭터시트를 같이 넣으면 고양이가 둘로 나와서). python edit1.py 원본.png 이름 장수 "문장" [lora세기] [lumi|bani|both]"""
import sys, os, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); a, name, n, p = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; st = float(sys.argv[5]) if len(sys.argv) > 5 else .8; who = sys.argv[6] if len(sys.argv) > 6 else "lumi"
gen.use_3d(); gen.ensure_server(); gen.CHARLORA = st; up = gen.upload(os.path.join(H, a))
for i in range(n):
    g = gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"] = up; g["positive"]["inputs"]["prompt"] = p + " No readable text, no logos, no people."
    g["latent"]["inputs"].update(width=768, height=1344); s = random.randrange(2**48); g["sampler"]["inputs"]["seed"] = s; g["save"]["inputs"]["filename_prefix"] = "lumivani/1223-01/" + name
    if st: gen.add_charlora(g, who)
    for f in gen.run(g)[0]: d = gen.unused(os.path.join(H, "후보"), name, ".png"); shutil.copy2(f, d); print("완료", os.path.basename(d), "seed=%d" % s, flush=True)

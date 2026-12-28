# -*- coding: utf-8 -*-
"""기준 차 부분 고치기 (Qwen Image Edit 2511 품질판 40스텝). python 고치기.py 작업.json
작업: [{"name","src","box":[x0,y0,x1,y1],"size":[w,h],"p","seed","n"}]  box만 잘라 크게 편집 → 후보/이름_01.png (잘린 크기 그대로 확대본)"""
import sys, os, json, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(D, "후보")
gen.ensure_server()
for j in json.load(open(sys.argv[1], encoding="utf-8")):
    w, h = j["size"]; c = os.path.join(K, "_in_%s.png" % j["name"])
    Image.open(os.path.join(D, j["src"])).convert("RGB").crop(j["box"]).resize((w, h), Image.LANCZOS).save(c)
    for i in range(j.get("n", 3)):
        s = j["seed"] + i
        try:
            g = gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"] = gen.upload(c)
            del g["scale"]                      # 비율이 바뀌면 위치가 어긋나므로 크기 맞춤을 뺀다
            for n in ("positive", "negative"): g[n]["inputs"]["image1"] = ["image1", 0]
            g["positive"]["inputs"]["prompt"] = j["p"]; g["latent"]["inputs"].update(width=w, height=h)
            g["sampler"]["inputs"].update(model=["cfgnorm", 0], steps=40, cfg=4.0, seed=s)
            g["save"]["inputs"]["filename_prefix"] = "lumivani/basecar_fix/x"
            fs, sec = gen.run(g)
            for f in fs:
                d = gen.unused(K, j["name"], ".png"); shutil.copy2(f, d); print("완료", os.path.basename(d), "%.0f초" % sec, s, flush=True)
                open(os.path.join(D, "기록.jsonl"), "a", encoding="utf-8").write(json.dumps({"file": os.path.basename(d), "seed": s, **{k: j[k] for k in ("src", "box", "size", "p")}}, ensure_ascii=False) + "\n")
        except Exception as e: print("실패", j["name"], s, e, flush=True)

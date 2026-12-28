# -*- coding: utf-8 -*-
"""변신재료 후보 뽑기 (Qwen Image Edit 2511 품질판 40스텝). python 뽑기.py 작업.json
[{"name","src","box"(없으면 전체),"size":[w,h],"p","seed","n","mask":[[x,y]..](원본 좌표. 있으면 이 안만 그리고 밖은 원본에 고정)}] 결과는 후보\\이름_01.png, 시드는 기록.jsonl"""
import sys, os, json, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(D, "후보")
gen.ensure_server()
for j in json.load(open(sys.argv[1], encoding="utf-8")):
    w, h = j["size"]; c = os.path.join(K, "_in_%s.png" % j["name"]); m = Image.open(os.path.join(D, j["src"])).convert("RGB")
    if j.get("box"): m = m.crop(j["box"])
    if m.size != (w, h): m = m.resize((w, h), Image.LANCZOS)
    m.save(c)
    if j.get("mask"):
        x0, y0, x1, y1 = j.get("box") or (0, 0, w, h); mk = Image.new("RGB", (w, h)); mc = os.path.join(K, "_mask_%s.png" % j["name"])
        ImageDraw.Draw(mk).polygon([((x-x0)*w/(x1-x0), (y-y0)*h/(y1-y0)) for x, y in j["mask"]], fill=(255,)*3); mk.save(mc)
    for i in range(j.get("n", 4)):
        s = j["seed"] + i
        try:
            g = gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"] = gen.upload(c); del g["scale"]
            for n in ("positive", "negative"): g[n]["inputs"]["image1"] = ["image1", 0]
            g["positive"]["inputs"]["prompt"] = j["p"]; g["latent"]["inputs"].update(width=w, height=h)
            g["sampler"]["inputs"].update(model=["cfgnorm", 0], steps=40, cfg=4.0, seed=s)
            if j.get("mask"):
                g["mk"] = {"class_type": "LoadImageMask", "inputs": {"image": gen.upload(mc), "channel": "red"}}
                g["enc"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["image1", 0], "vae": ["vae", 0]}}
                g["latent"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["enc", 0], "mask": ["mk", 0]}}
            g["save"]["inputs"]["filename_prefix"] = "lumivani/bagplate/x"
            fs, sec = gen.run(g)
            for f in fs:
                d = gen.unused(K, j["name"], ".png"); shutil.copy2(f, d); print("완료", os.path.basename(d), "%.0f초" % sec, s, flush=True)
                open(os.path.join(D, "기록.jsonl"), "a", encoding="utf-8").write(json.dumps({"file": os.path.basename(d), "seed": s, **{k: j.get(k) for k in ("src", "box", "size", "p")}}, ensure_ascii=False) + "\n")
        except Exception as e: print("실패", j["name"], s, e, flush=True)

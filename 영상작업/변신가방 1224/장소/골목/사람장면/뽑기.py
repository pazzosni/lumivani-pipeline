# -*- coding: utf-8 -*-
"""사람 장면 후보 뽑기 (Qwen Image Edit 2511 품질판 40스텝). python 뽑기.py 작업.json [이름,이름]
[{"name","imgs":[경로..최대3, 첫 장이 바탕],"box"(첫 장에서 자를 곳),"size":[w,h],"mask":[[[x,y]..]..](첫 장 좌표. 이 안만 새로 그림),"blur","p","seed","n"}]
box가 있으면 원본 자리에 다시 붙인 전체 그림을 후보\\이름_01.png로, 자른 그대로는 후보\\이름_01_crop.png로 둔다. 시드는 기록.jsonl"""
import sys, os, json, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(D, "후보"); os.makedirs(K, exist_ok=True)
gen.ensure_server(); only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
for j in json.load(open(os.path.join(D, sys.argv[1]), encoding="utf-8")):
    if only and j["name"] not in only: continue
    w, h = j["size"]; ims = []; base = None
    for k, s in enumerate(j.get("imgs", [])):
        m = Image.open(os.path.join(D, s)).convert("RGB")
        if k == 0:
            base = m
            if j.get("box"): m = m.crop(j["box"])
            if j.get("box") or j.get("mask"): m = m.resize((w, h), Image.LANCZOS)
        c = os.path.join(K, "_in_%s_%d.png" % (j["name"], k)); m.save(c); ims.append(c)
    mk = None
    if j.get("mask"):
        full = Image.new("L", base.size); dr = ImageDraw.Draw(full)
        for p in j["mask"]: dr.polygon([tuple(q) for q in p], fill=255)
        for p in j.get("keep", []): dr.polygon([tuple(q) for q in p], fill=0)
        mk = full.crop(j["box"]) if j.get("box") else full; mk = mk.resize((w, h), Image.LANCZOS); mc = os.path.join(K, "_mask_%s.png" % j["name"]); mk.convert("RGB").save(mc)
    for i in range(j.get("n", 3)):
        s = j["seed"] + i
        try:
            g = gen.load("qwen_edit_api.json"); del g["scale"], g["image1"], g["lora"]
            for n in ("positive", "negative"): g[n]["inputs"].pop("image1", None)
            for k, c in enumerate(ims, 1):
                g["image%d" % k] = {"class_type": "LoadImage", "inputs": {"image": gen.upload(c)}}
                for n in ("positive", "negative"): g[n]["inputs"]["image%d" % k] = ["image%d" % k, 0]
            g["positive"]["inputs"]["prompt"] = j["p"]; g["negative"]["inputs"]["prompt"] = j.get("neg", " "); g["latent"]["inputs"].update(width=w, height=h)
            g["sampler"]["inputs"].update(model=["cfgnorm", 0], steps=40, cfg=4.0, seed=s)
            if mk:
                g["mk"] = {"class_type": "LoadImageMask", "inputs": {"image": gen.upload(mc), "channel": "red"}}
                g["enc"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["image1", 0], "vae": ["vae", 0]}}
                g["latent"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["enc", 0], "mask": ["mk", 0]}}
            g["save"]["inputs"]["filename_prefix"] = "lumivani/bagman/x"
            fs, sec = gen.run(g)
            for f in fs:
                d = gen.unused(K, j["name"], ".png")
                if j.get("box"):
                    x0, y0, x1, y1 = j["box"]; shutil.copy2(f, d[:-4] + "_crop.png"); r = Image.open(f).convert("RGB").resize((x1-x0, y1-y0), Image.LANCZOS)
                    a = full.crop(j["box"]).filter(ImageFilter.GaussianBlur(j.get("blur", 5))) if mk else Image.new("L", r.size, 255)
                    o = base.copy(); o.paste(r, (x0, y0), a); o.save(d)
                else: shutil.copy2(f, d)
                print("완료", os.path.basename(d), "%.0f초" % sec, s, flush=True)
                open(os.path.join(D, "기록.jsonl"), "a", encoding="utf-8").write(json.dumps({"file": os.path.basename(d), "seed": s, **{k: j.get(k) for k in ("imgs", "box", "size", "mask", "keep", "p")}}, ensure_ascii=False) + "\n")
        except Exception as e: print("실패", j["name"], s, e, flush=True)

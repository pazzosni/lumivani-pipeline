# -*- coding: utf-8 -*-
"""재제작 시험 그림. python im.py 작업.json
[{"name","p","n","seed","size":"864x1536", "i2i":"그림(약하게 다시)","dn":0.25, "edit":["그림_v2",..]=Qwen Edit}]  {키}는 문장.json"""
import sys, os, json, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); OUT = os.path.join(R, "그림_v2")
T = json.load(open(os.path.join(H, "문장.json"), encoding="utf-8")); gen.ensure_server()
for j in json.load(open(sys.argv[1], encoding="utf-8")):
    p = j["p"]
    for _ in range(3):
        for k, v in T.items(): p = p.replace("{%s}" % k, v)
    w, h = map(int, j.get("size", "864x1536").split("x"))
    for i in range(j.get("n", 1)):
        s = j["seed"] + i if "seed" in j else random.randrange(2**48); px = "lumivani/sf1re/" + j["name"]
        try:
            if j.get("edit"):
                g = gen.load("qwen_edit_api.json")
                for k, r in enumerate(j["edit"], 1):
                    g["image%d" % k] = {"class_type": "LoadImage", "inputs": {"image": gen.upload(os.path.join(R, r))}}
                    for n in ("positive", "negative"): g[n]["inputs"]["image%d" % k] = ["image%d" % k, 0]
                g["positive"]["inputs"]["prompt"] = p; g["latent"]["inputs"].update(width=w, height=h); g["sampler"]["inputs"]["seed"] = s
                if j.get("q"): g["sampler"]["inputs"].update(model=["cfgnorm", 0], steps=40, cfg=4.0)
                g["save"]["inputs"]["filename_prefix"] = px
            else:
                g = gen.build_bg(p, s, w, h, px)
                if j.get("i2i"):
                    g["src"] = {"class_type": "LoadImage", "inputs": {"image": gen.upload(os.path.join(R, j["i2i"]))}}
                    g["srcs"] = {"class_type": "ImageScale", "inputs": {"image": ["src", 0], "upscale_method": "lanczos", "width": w, "height": h, "crop": "center"}}
                    g["enc"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["srcs", 0], "vae": ["vae", 0]}}
                    g["sampler"]["inputs"].update(latent_image=["enc", 0], denoise=j.get("dn", 0.25), steps=j.get("steps", 8))
            fs, sec = gen.run(g)
            for f in fs:
                d = gen.unused(OUT, j["name"], ".png"); shutil.copy2(f, d); print("완료", os.path.basename(d), "%.0f초" % sec, s, flush=True)
                open(os.path.join(R, "로그_v2", "그림기록.jsonl"), "a", encoding="utf-8").write(json.dumps({**j, "file": os.path.basename(d), "seed": s, "p": p}, ensure_ascii=False) + "\n")
        except Exception as e: print("실패", j["name"], e, flush=True)

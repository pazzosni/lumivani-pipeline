# -*- coding: utf-8 -*-
"""일상불편SF 2편 그림 뽑기. python img.py 작업.json
[{"name","out"(변신가방 폴더 안),"p","n","imgs":[..](있으면 Qwen Edit, 없으면 Z-Image),"size":"768x1344","seed","q":1(품질판)}]
{PERSON}{BAG}{CAR}{HELI}{LOOK}{airport}.. 는 문장.json 값으로 바뀐다. 시드·문장은 로그\그림기록.jsonl"""
import sys, json, os, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
T = json.load(open(os.path.join(H, "문장.json"), encoding="utf-8")); os.makedirs(os.path.join(H, "로그"), exist_ok=True)
def fill(p):
    for k, v in T.items(): p = p.replace("{%s}" % k, v)
    return p
gen.ensure_server()
for j in json.load(open(sys.argv[1], encoding="utf-8")):
    w, h = map(int, j.get("size", "768x1344").split("x")); out = os.path.join(R, j["out"]); os.makedirs(out, exist_ok=True); p = fill(j["p"])
    for i in range(j.get("n", 3)):
        s = j["seed"] + i if j.get("seed") else random.randrange(2**48); px = "lumivani/sfday2/" + j["name"]
        try:
            if j.get("imgs"):
                g = gen.load("qwen_edit_api.json")
                for k, r in enumerate(j["imgs"], 1):
                    g["image%d" % k] = {"class_type": "LoadImage", "inputs": {"image": gen.upload(os.path.join(R, r))}}
                    for n in ("positive", "negative"): g[n]["inputs"]["image%d" % k] = ["image%d" % k, 0]
                g["positive"]["inputs"]["prompt"] = p; g["latent"]["inputs"].update(width=w, height=h); g["sampler"]["inputs"]["seed"] = s
                if j.get("q"): g["sampler"]["inputs"].update(model=["cfgnorm", 0], steps=40, cfg=4.0)
                g["save"]["inputs"]["filename_prefix"] = px
            else: g = gen.build_bg(p, s, w, h, px)
            fs, sec = gen.run(g)
            for f in fs:
                d = gen.unused(out, j["name"], ".png"); shutil.copy2(f, d); print("완료", os.path.basename(d), "%.0f초" % sec, "seed=%d" % s, flush=True)
                open(os.path.join(H, "로그", "그림기록.jsonl"), "a", encoding="utf-8").write(json.dumps({"file": os.path.relpath(d, R), "seed": s, "imgs": j.get("imgs"), "p": p, "sec": round(sec)}, ensure_ascii=False) + "\n")
        except Exception as e: print("실패", j["name"], e, flush=True)

# -*- coding: utf-8 -*-
"""0101-01 그림 뽑기. python -X utf8 img.py 그림.json [-n 4] [--only c1,c2] [--dry]
줄: {name, refs:["lumi","bani","그림/set.png"], prompt, lora:[..], ls:세기, n, seed}. refs가 비면 배경 그림(Z-Image). 결과 후보/, 시드는 후보/기록.txt"""
import sys, os, json, random, shutil, argparse
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); gen.use_3d(); OUT = os.path.join(H, "후보")
ap = argparse.ArgumentParser(); ap.add_argument("jobs"); ap.add_argument("-n", type=int, default=4); ap.add_argument("--only"); ap.add_argument("--ls", type=float); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
D = json.load(open(os.path.join(H, a.jobs), encoding="utf-8")); T = D["공통"]; R = {"lumi": gen.LUMI, "bani": gen.BANI}
def text(j):
    p = j["prompt"]
    for k, v in T.items(): p = p.replace("{" + k + "}", v)
    return " and ".join(gen.CL[L][1] for L in j.get("lora", [])) + (". " if j.get("lora") else "") + p
def graph(j, s):
    pre = "lumivani/0101-01/" + j["name"]
    if not j["refs"]: return gen.build_bg(text(j), s, 768, 1344, pre)
    g = gen.load("qwen_edit_api.json")
    for k, r in enumerate(j["refs"], 1):
        nm = f"image{k}"; p = gen.upload(R.get(r) or os.path.join(H, r))
        if k == 1: g[nm]["inputs"]["image"] = p
        else:
            g[nm] = {"class_type": "LoadImage", "inputs": {"image": p}}
            for n in ("positive", "negative"): g[n]["inputs"][nm] = [nm, 0]
    g["positive"]["inputs"]["prompt"] = text(j); g["latent"]["inputs"].update(width=768, height=1344); q = g["sampler"]["inputs"]; q["seed"] = s
    if j.get("quality"): q.update(model=["cfgnorm", 0], steps=40, cfg=4.0)
    for L in j.get("lora", []):
        st = a.ls if a.ls is not None else j.get("ls", 1.0)
        if st: g["cl_" + L] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": q["model"], "lora_name": gen.CL[L][0], "strength_model": st}}; q["model"] = ["cl_" + L, 0]
    g["save"]["inputs"]["filename_prefix"] = pre; return g
J = [j for j in D["컷"] if not a.only or j["name"] in a.only.split(",")]
if a.dry:
    for j in J: print(j["name"], j["refs"], "\n  ", text(j), "\n")
    sys.exit()
miss = [r for j in J for r in j["refs"] if r not in R and not os.path.exists(os.path.join(H, r))]
if miss: sys.exit("먼저 골라 둘 그림이 없습니다: " + ", ".join(sorted(set(miss))))
gen.ensure_server(); bad = 0
for j in J:
    for i in range(j.get("n", a.n)):
        s = j["seed"] + i if j.get("seed") else random.randrange(2**48)
        try:
            fs, sec = gen.run(graph(j, s)); d = gen.unused(OUT, j["name"], ".png"); shutil.copy2(fs[0], d); r = "%s %.0f초 seed=%d ls=%s" % (os.path.basename(d), sec, s, a.ls if a.ls is not None else j.get("ls", 1.0))
            print(r, flush=True); open(os.path.join(OUT, "기록.txt"), "a", encoding="utf-8").write(r + "\n")
        except Exception as e: bad += 1; print("실패", j["name"], e, flush=True)
sys.exit(bool(bad))

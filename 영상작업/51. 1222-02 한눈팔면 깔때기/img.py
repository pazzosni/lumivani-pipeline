# -*- coding: utf-8 -*-
"""1222-02 그림 뽑기: gen.py의 Qwen Edit 워크플로에 참고 그림(최대 3장)과 문장을 자유롭게 넣는다.
사용: python img.py jobs.json [-n 4] [--only a,b]   jobs = [{"name","refs":[..],"prompt","lora":["lumi","bani"],"n","size","quality"}]
refs: lumi / bani / 파일이름(편 폴더 기준)"""
import sys, os, json, random, shutil, argparse
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); gen.use_3d()
ap = argparse.ArgumentParser(); ap.add_argument("jobs"); ap.add_argument("-n", type=int, default=4); ap.add_argument("--only"); a = ap.parse_args()
R = {"lumi": gen.LUMI, "bani": gen.BANI}
gen.ensure_server()
for j in json.load(open(os.path.join(H, a.jobs), encoding="utf-8")):
    if a.only and j["name"] not in a.only.split(","): continue
    for i in range(j.get("n", a.n)):
        g = gen.load("qwen_edit_api.json")
        for k, r in enumerate(j["refs"], 1):
            nm = f"image{k}"; p = gen.upload(R.get(r) or os.path.join(H, r))
            if k == 1: g[nm]["inputs"]["image"] = p
            else:
                g[nm] = {"class_type": "LoadImage", "inputs": {"image": p}}
                for n in ("positive", "negative"): g[n]["inputs"][nm] = [nm, 0]
        g["positive"]["inputs"]["prompt"] = j["prompt"]
        w, h = map(int, j.get("size", "768x1344").split("x")); g["latent"]["inputs"].update(width=w, height=h)
        s = random.randrange(2**48); q = g["sampler"]["inputs"]; q["seed"] = s
        if j.get("quality"): q.update(model=["cfgnorm", 0], steps=40, cfg=4.0)
        for L in j.get("lora", []):
            nm, tag = gen.CL[L]; src = q["model"]
            g["cl_" + L] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": src, "lora_name": nm, "strength_model": j.get("ls", 1.0)}}; q["model"] = ["cl_" + L, 0]
        g["save"]["inputs"]["filename_prefix"] = "lumivani/1222-02/" + j["name"]
        try:
            fs, sec = gen.run(g)
            for f in fs: d = gen.unused(os.path.join(H, "후보"), j["name"], ".png"); shutil.copy2(f, d); print("완료", os.path.basename(d), "%.0f초 seed=%d" % (sec, s), flush=True)
        except Exception as e: print("실패", j["name"], e, flush=True)

# -*- coding: utf-8 -*-
"""v10 시험. python t10.py img 그림.json  /  python t10.py vid 영상.json   결과: 이 폴더의 그림\\, 영상\\ (덮어쓰지 않음)
경로는 변신가방 1224 폴더 기준"""
import sys, os, json, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H)); gen.VLORA = None
T = json.load(open(os.path.join(H, "문장14.json"), encoding="utf-8"))
kind, f = sys.argv[1:3]; OUT = os.path.join(H, {"img": "그림12", "vid": "영상15"}[kind]); os.makedirs(OUT, exist_ok=True)
gen.ensure_server()
for j in json.load(open(os.path.join(H, f), encoding="utf-8")):
    p = j["p"]
    for k, v in T.items(): p = p.replace("{%s}" % k, v)
    for i in range(j.get("n", 2)):
        s = j["seed"] + i if j.get("seed") else random.randrange(2**48); px = "lumivani/bag15/" + j["name"]
        try:
            if kind == "img":
                g = gen.load("qwen_edit_api.json")
                for k, r in enumerate(j["imgs"], 1):
                    g["image%d" % k] = {"class_type": "LoadImage", "inputs": {"image": gen.upload(os.path.join(R, r))}}
                    for n in ("positive", "negative"): g[n]["inputs"]["image%d" % k] = ["image%d" % k, 0]
                g["positive"]["inputs"]["prompt"] = p; g["latent"]["inputs"].update(width=j.get("w", 1008), height=j.get("h", 1792)); g["sampler"]["inputs"]["seed"] = s
                if j.get("q"): g["sampler"]["inputs"].update(model=["cfgnorm", 0], steps=40, cfg=4.0)
                g["save"]["inputs"]["filename_prefix"] = px
            else:
                os.environ["WAN_NEG"] = T["NEG"] + j.get("neg", "")
                g = gen.build_video(os.path.join(R, j["a"]) + (" > " + os.path.join(R, j["b"]) if j.get("b") else ""), p, s, "quality", 720, 1280, j.get("f", 25), px)
                g["sampler_high"]["inputs"]["cfg"] = j.get("cfgh", 3.5)
                g["shift_low"]["inputs"]["model"] = ["lora_low", 0]; g["sampler_low"]["inputs"].update(steps=4, cfg=1.0, start_at_step=2, end_at_step=4)
            fs, sec = gen.run(g)
            for x in fs:
                d = gen.unused(OUT, j["name"], os.path.splitext(x)[1]); shutil.copy2(x, d); print("완료", os.path.basename(d), "%.0f초" % sec, "seed=%d" % s, flush=True)
                open(os.path.join(H, "기록.jsonl"), "a", encoding="utf-8").write(json.dumps({**j, "file": os.path.basename(d), "seed": s, "sec": round(sec)}, ensure_ascii=False) + "\n")
        except Exception as e: print("실패", j["name"], e, flush=True)

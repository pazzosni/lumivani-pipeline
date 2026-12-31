# -*- coding: utf-8 -*-
"""0101-01 클립 뽑기(51의 vid2.py 빠른 동작 설정). python -X utf8 vid.py 영상.json [-n 2] [--only c1,c2] [--dry]
줄: {name,a,b?,p,neg?,f,seed?,vl?,cfgh?}. vl=뒤 단계 자체 영상 LoRA 세기(기본 1, 캐릭터가 없으면 0). 결과 클립/, 시드는 클립/기록.txt"""
import sys, os, json, random, shutil, argparse
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "클립"); gen.VLORA = None
ap = argparse.ArgumentParser(); ap.add_argument("jobs"); ap.add_argument("-n", type=int, default=2); ap.add_argument("--only"); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
D = json.load(open(os.path.join(H, a.jobs), encoding="utf-8")); J = [j for j in D["컷"] if not a.only or j["name"] in a.only.split(",")]
P = lambda x: os.path.join(H, x)
def lora(g, key, name, st):
    src = g["shift_" + key]["inputs"]; n = "x%s_%s" % (key, len(g)); g[n] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": src["model"], "lora_name": name, "strength_model": st}}; src["model"] = [n, 0]
miss = sorted({x for j in J for x in (j["a"], j.get("b")) if x and not os.path.exists(P(x))})
if a.dry:
    for j in J: print(j["name"], j["f"], j["a"], j.get("b"), "\n  ", j["p"] + " " + D["공통"], "\n")
    print("아직 없는 그림:", miss); sys.exit()
if miss: sys.exit("그림이 없습니다: " + ", ".join(miss))
gen.ensure_server(); bad = 0
for j in J:
    for i in range(j.get("n", a.n)):
        s = j["seed"] + i if j.get("seed") else random.randrange(2**48); os.environ["WAN_NEG"] = D["neg"] + j.get("neg", "")
        g = gen.build_video(P(j["a"]) + (" > " + P(j["b"]) if j.get("b") else ""), j["p"] + " " + D["공통"], s, "quality", 720, 1280, j["f"], "lumivani/0101-01v/" + j["name"])
        g["sampler_high"]["inputs"].update(steps=20, cfg=j.get("cfgh", 5), end_at_step=10); lora(g, "low", "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors", 1.0); g["sampler_low"]["inputs"].update(steps=4, cfg=1.0, start_at_step=2, end_at_step=4)
        for x in ("high", "low"): g["shift_" + x]["inputs"]["shift"] = 5.0
        if j.get("vl", 1): lora(g, "low", D["vlora"] + "_low_noise.safetensors", j.get("vl", 1))
        try:
            fs, sec = gen.run(g); d = gen.unused(OUT, j["name"], os.path.splitext(fs[0])[1]); shutil.copy2(fs[0], d); r = "%s %.0f초 seed=%d f=%d" % (os.path.basename(d), sec, s, j["f"])
            print(r, flush=True); open(os.path.join(OUT, "기록.txt"), "a", encoding="utf-8").write(r + "\n")
        except Exception as e: bad += 1; print("실패", j["name"], e, flush=True)
sys.exit(bool(bad))

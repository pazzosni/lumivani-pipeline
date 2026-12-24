# -*- coding: utf-8 -*-
"""변신가방 영상 뽑기 (Wan 2.2, 자체 LoRA 없음). python vid.py 작업.json
[{"name","a":"공항/A.png","b":"공항/B.png"(끝 그림, 없어도 됨),"p","neg","f":33,"n":2,"mode":"fast|mix|q","cfgh":5,"seed","w":720,"h":1280}]
fast=4스텝, mix=앞 단계 품질판+뒤 단계 4스텝(빠른 동작), q=20스텝 품질판. 결과는 영상\\, 시드·문장은 로그\\영상기록.jsonl"""
import sys, os, json, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); OUT = os.path.join(R, "영상"); os.makedirs(OUT, exist_ok=True)
T = json.load(open(os.path.join(H, "문장.json"), encoding="utf-8")); gen.VLORA = None
NEG = "慢动作，缓慢，慢镜头，动作迟缓，融化，液体，变形的金属，软塌塌，镜头移动，背景变化，换人，脸部扭曲，多余的手臂，多余的轮子，文字，字母，标志，商标"
gen.ensure_server()
for j in json.load(open(sys.argv[1], encoding="utf-8")):
    p = j["p"]
    for k, v in T.items(): p = p.replace("{%s}" % k, v)
    im = os.path.join(R, j["a"]) + (" > " + os.path.join(R, j["b"]) if j.get("b") else ""); m = j.get("mode", "fast")
    os.environ["WAN_NEG"] = NEG + j.get("neg", "")
    for i in range(j.get("n", 1)):
        s = j["seed"] + i if j.get("seed") else random.randrange(2**48)
        try:
            g = gen.build_video(im, p, s, "fast" if m == "fast" else "quality", j.get("w", 720), j.get("h", 1280), j.get("f", 33), "lumivani/bag1224/" + j["name"])
            hi, lo = g["sampler_high"]["inputs"], g["sampler_low"]["inputs"]
            if m != "fast": hi["cfg"] = j.get("cfgh", 5 if m == "mix" else 3.5)
            if m == "mix":
                g["shift_low"]["inputs"]["model"] = ["lora_low", 0]; lo.update(steps=4, cfg=1.0, start_at_step=2, end_at_step=4)
            fs, sec = gen.run(g)
            for f in fs:
                d = gen.unused(OUT, j["name"] + "_" + m, os.path.splitext(f)[1]); shutil.copy2(f, d); print("완료", os.path.basename(d), "%.0f초" % sec, "seed=%d" % s, flush=True)
                open(os.path.join(H, "로그", "영상기록.jsonl"), "a", encoding="utf-8").write(json.dumps({**j, "file": os.path.basename(d), "seed": s, "sec": round(sec), "p": p}, ensure_ascii=False) + "\n")
        except Exception as e: print("실패", j["name"], e, flush=True)

# -*- coding: utf-8 -*-
"""재제작 시험 영상 (Wan 2.2 i2v). python vid.py 작업.json
[{"name","a":"그림/..","b":"그림/..(끝 그림)","p","neg","f":81,"n":3,"seed","mode":"q|mix","steps":20,"cfgh":3.5,"cfgl":3.5,"shift":5}]
fast=4스텝 빠른판(느린 동작이 잘 나옴), q=lightx2v 없는 품질판, mix=vid2.py 빠른 동작 설정(앞 품질판+뒤 4스텝). 81장을 30fps 그대로 저장(보간·복제 없음). 잠재값도 저장해 나중에 무손실로 다시 풀 수 있다."""
import sys, os, json, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); OUT = os.path.join(R, "영상_v2")
T = json.load(open(os.path.join(H, "문장.json"), encoding="utf-8")); gen.VLORA = None; gen.ensure_server()
NEG = "融化，液体，变形，物体突然出现，物体消失，文字，字母，标志，商标，动画，3D渲染，游戏画面"
for j in json.load(open(sys.argv[1], encoding="utf-8")):
    p = j["p"]
    for _ in range(3):
        for k, v in T.items(): p = p.replace("{%s}" % k, v)
    im = os.path.join(R, j["a"]) + (" > " + os.path.join(R, j["b"]) if j.get("b") else ""); m = j.get("mode", "q")
    os.environ["WAN_NEG"] = NEG + j.get("neg", "")
    for i in range(j.get("n", 1)):
        s = j["seed"] + i if "seed" in j else random.randrange(2**48); nm = "%s_%s_s%d" % (j["name"], m, s)
        if os.path.exists(os.path.join(OUT, nm + ".mp4")): continue
        try:
            g = gen.build_video(im, p, s, "fast" if m == "fast" else "quality", j.get("w", 720), j.get("h", 1280), j.get("f", 81), "lumivani/sf1re/" + nm)
            n = j.get("steps", 20); k = n // 2; hi, lo = g["sampler_high"]["inputs"], g["sampler_low"]["inputs"]
            if m != "fast": hi.update(steps=n, cfg=j.get("cfgh", 5 if m == "mix" else 3.5), end_at_step=k); lo.update(steps=n, cfg=j.get("cfgl", 3.5), start_at_step=k, end_at_step=n)
            if m == "mix": g["shift_low"]["inputs"]["model"] = ["lora_low", 0]; lo.update(steps=4, cfg=1.0, start_at_step=2, end_at_step=4)
            for x in ("high", "low"): g["shift_" + x]["inputs"]["shift"] = j.get("shift", 5.0)
            g["video"]["inputs"]["fps"] = 30.0
            g["lat"] = {"class_type": "SaveLatent", "inputs": {"samples": ["sampler_low", 0], "filename_prefix": "lumivani/sf1re/lat_" + nm}}
            fs, sec = gen.run(g)
            for f in fs:
                if f.endswith(".mp4"): shutil.copy2(f, os.path.join(OUT, nm + ".mp4"))
            print("완료", nm, "%.0f초" % sec, flush=True)
            open(os.path.join(R, "로그_v2", "영상기록.jsonl"), "a", encoding="utf-8").write(json.dumps({**j, "file": nm, "seed": s, "sec": round(sec), "p": p, "out": fs}, ensure_ascii=False) + "\n")
        except Exception as e: print("실패", nm, e, flush=True)

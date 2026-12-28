# -*- coding: utf-8 -*-
"""사람 장면 영상 (Wan 2.2 빠른판 4스텝, 720x1280, 81장, 30fps 그대로. 보간·복제·캐릭터 LoRA 없음). python 영상뽑기.py 작업.json [이름,이름]
[{"name","a":시작 그림,"b":끝 그림(없어도 됨),"p","seed","n","mode":"fast|mix"}]  결과는 영상\\이름_s시드.mp4, 시드·문장은 영상\\기록.jsonl"""
import sys, os, json, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
D = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(D, "영상"); gen.VLORA = None; gen.ensure_server()
os.environ["WAN_NEG"] = "融化，变形，多余的手指，多余的手臂，物体突然出现，物体消失，文字，标志，动画，3D渲染，镜头移动"
only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
for j in json.load(open(os.path.join(D, sys.argv[1]), encoding="utf-8")):
    if only and j["name"] not in only: continue
    im = os.path.join(D, j["a"]) + (" > " + os.path.join(D, j["b"]) if j.get("b") else ""); m = j.get("mode", "fast")
    for i in range(j.get("n", 4)):
        s = j["seed"] + i; nm = "%s_s%d" % (j["name"], s); d = os.path.join(O, nm + ".mp4")
        if os.path.exists(d): continue
        try:
            g = gen.build_video(im, j["p"], s, "fast" if m == "fast" else "quality", 720, 1280, j.get("f", 81), "lumivani/bagman/" + nm)
            if m == "mix":
                g["sampler_high"]["inputs"]["cfg"] = j.get("cfgh", 5); g["shift_low"]["inputs"]["model"] = ["lora_low", 0]; g["sampler_low"]["inputs"].update(steps=4, cfg=1.0, start_at_step=2, end_at_step=4)
            g["video"]["inputs"]["fps"] = 30.0
            fs, sec = gen.run(g)
            shutil.copy2([f for f in fs if f.endswith(".mp4")][0], d); print("완료", nm, "%.0f초" % sec, flush=True)
            open(os.path.join(O, "기록.jsonl"), "a", encoding="utf-8").write(json.dumps({**j, "file": nm, "seed": s, "sec": round(sec)}, ensure_ascii=False) + "\n")
        except Exception as e: print("실패", nm, e, flush=True)

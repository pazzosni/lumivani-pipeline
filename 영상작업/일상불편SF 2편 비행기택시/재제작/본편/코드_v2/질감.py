# -*- coding: utf-8 -*-
"""밑그림 프레임(_작업/컷/*.png)에 실제 촬영 질감을 입힌다. 움직임과 모양은 밑그림을 따르고, 뒤쪽 잡음 단계만 Wan으로 다시 그린다.
python 질감.py 작업.json   [{"name","dir":"_작업/4a","p","n","seed","steps":16,"start":13,"f":81,"b":true}]  start가 클수록 밑그림을 그대로 둔다"""
import sys, os, json, shutil, subprocess
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); T = json.load(open(os.path.join(H, "문장.json"), encoding="utf-8")); gen.VLORA = None; gen.ensure_server()
for j in json.load(open(sys.argv[1], encoding="utf-8")):
    d = os.path.join(R, j["dir"]); f = j.get("f", 81); a = j.get("from", 0); p = j["p"]
    for _ in range(3):
        for k, v in T.items(): p = p.replace("{%s}" % k, v)
    mv = os.path.join(R, "_작업_v2", "draft_%s.mp4" % j["name"]); subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-start_number", str(a), "-i", os.path.join(d, "%03d.png"), "-frames:v", str(f), "-c:v", "libx264", "-crf", "4", "-pix_fmt", "yuv444p", mv], check=True)
    for i in range(j.get("n", 1)):
        s = j["seed"] + i; st, b = j.get("steps", 16), j.get("start", 13); nm = "%s_t%d_s%d" % (j["name"], b, s); out = os.path.join(R, "영상_v2", nm + ".mp4")
        if os.path.exists(out): continue
        try:
            im = os.path.join(d, "%03d.png" % a) if not j.get("a") else os.path.join(R, j["a"]); im += " > " + (os.path.join(R, j["bimg"]) if j.get("bimg") else os.path.join(d, "%03d.png" % (a + f - 1)))
            g = gen.build_video(im, p, s, "fast", 720, 1280, f, "lumivani/sf2re/" + nm); g.pop("sampler_high"); g["vid"] = {"class_type": "LoadVideo", "inputs": {"file": gen.upload(mv)}}; g["cmp"] = {"class_type": "GetVideoComponents", "inputs": {"video": ["vid", 0]}}
            g["enc"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["cmp", 0], "vae": ["vae", 0]}}; g["sampler_low"]["inputs"].update(latent_image=["enc", 0], add_noise="enable", noise_seed=s, steps=st, start_at_step=b, end_at_step=st); g["video"]["inputs"]["fps"] = 30.0
            for k in ("unet_high", "lora_high", "shift_high"): g.pop(k, None)
            fs, sec = gen.run(g); shutil.copy2([x for x in fs if x.endswith(".mp4")][0], out); print("완료", nm, "%.0f초" % sec, flush=True)
            open(os.path.join(R, "로그_v2", "영상기록.jsonl"), "a", encoding="utf-8").write(json.dumps({**j, "file": nm, "seed": s, "sec": round(sec), "p": p}, ensure_ascii=False) + "\n")
        except Exception as e: print("실패", nm, e, flush=True)

# -*- coding: utf-8 -*-
"""1231-02 v2 영상: 일상 속도용. python vid2.py 작업.json — 줄마다 {name,a,b?,p,neg?,f,seed?,mode,vh,vl,cfgh,cfgl,steps,shift}
mode: q=품질판(LoRA 없이 전 구간), mix=앞 단계 품질판 + 뒤 단계 4스텝 LoRA, fast=기존 빠른판. vh/vl=자체 영상 LoRA 세기(앞/뒤 단계). gen.py는 안 고침"""
import sys, os, json, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); NEG = json.load(open(os.path.join(H, "v.json"), encoding="utf-8"))["neg"]
SLOW = "，慢动作，缓慢，慢镜头，动作迟缓，静止不动"
OUT = os.path.join(H, "후보영상_v2"); os.makedirs(OUT, exist_ok=True); gen.ensure_server()
def lora(g, key, name, st):
    src = g["shift_" + key]["inputs"]; n = "x%s_%s" % (key, len(g))
    g[n] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": src["model"], "lora_name": name, "strength_model": st}}; src["model"] = [n, 0]
for j in json.load(open(sys.argv[1], encoding="utf-8")):
    im = os.path.join(H, j["a"]) + (" > " + os.path.join(H, j["b"]) if j.get("b") else "")
    m = j.get("mode", "q"); s = j.get("seed") or random.randrange(2**48); gen.VLORA = None
    os.environ["WAN_NEG"] = (NEG.replace("，跳起来", "") if j.get("fall") else NEG).replace("，运动模糊", "") + SLOW + j.get("neg", "")
    g = gen.build_video(im, j["p"], s, "fast" if m == "fast" else "quality", 720, 1280, j.get("f", 25), "lumivani/1231-02v/" + j["name"])
    if m != "fast":
        n = j.get("steps", 20); k = n // 2; hi, lo = g["sampler_high"]["inputs"], g["sampler_low"]["inputs"]
        hi.update(steps=n, cfg=j.get("cfgh", 3.5), end_at_step=k); lo.update(steps=n, cfg=j.get("cfgl", 3.5), start_at_step=k, end_at_step=n)
        if m == "mix": lora(g, "low", "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors", 1.0); lo.update(steps=4, cfg=1.0, start_at_step=2, end_at_step=4)
    for x in ("high", "low"): g["shift_" + x]["inputs"]["shift"] = j.get("shift", 5.0)
    if j.get("vh"): lora(g, "high", "lumivani_wan_v2_s1500_high_noise.safetensors", j["vh"])
    if j.get("vl"): lora(g, "low", "lumivani_wan_v2_s1500_low_noise.safetensors", j["vl"])
    try:
        fs, sec = gen.run(g)
        for f in fs:
            d = gen.unused(OUT, j["name"], os.path.splitext(f)[1]); shutil.copy2(f, d); r = "%s %.0f초 seed=%d %s" % (os.path.basename(d), sec, s, {k: v for k, v in j.items() if k in ("a", "b", "f", "mode", "vh", "vl", "cfgh")})
            print("완료", r, flush=True); open(os.path.join(OUT, "기록.txt"), "a", encoding="utf-8").write(r + "\n")
    except Exception as e: print("실패", j["name"], e, flush=True)

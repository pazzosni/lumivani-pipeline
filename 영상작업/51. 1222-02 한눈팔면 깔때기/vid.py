# -*- coding: utf-8 -*-
"""1222-02 영상: Wan 2.2 품질판 20스텝 49프레임. 컷마다 시작/끝 그림, 부정문, LoRA를 따로. 사용: python vid.py 1,6,8 [-n 1]"""
import sys, os, json, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(os.path.join(H, "v.json"), encoding="utf-8"))
N = int(sys.argv[3]) if len(sys.argv) > 3 else 1; LORA = ("lumivani_wan_v2_s1500", 1.0); gen.ensure_server()
for c in sys.argv[1].split(","):
    j = J[c]; im = os.path.join(H, j["a"]) + (" > " + os.path.join(H, j["b"]) if j.get("b") else "")
    for _ in range(N):
        gen.VLORA = LORA if j.get("lora", 1) else None; os.environ["WAN_NEG"] = J["neg"] + j.get("neg", "")
        s = random.randrange(2**48); g = gen.build_video(im, j["p"], s, "quality", 720, 1280, j.get("f", 49), "lumivani/1222-02/v" + c)
        try:
            fs, sec = gen.run(g)
            for f in fs: d = gen.unused(os.path.join(H, "후보영상"), "v" + c, os.path.splitext(f)[1]); shutil.copy2(f, d); print("완료", os.path.basename(d), "%.0f초 seed=%d" % (sec, s), flush=True)
        except Exception as e: print("실패", c, e, flush=True)

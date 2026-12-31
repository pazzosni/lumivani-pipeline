# -*- coding: utf-8 -*-
"""실사 클립: Wan2.2 빠른판 720x1280, 30fps 그대로 재생. vid.py jobs.json [이름,이름] """
import sys, os, json, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "후보v2"); gen.ensure_server(); keep = sys.argv[2].split(",") if len(sys.argv) > 2 else None
END = " Real documentary footage, handheld camera held almost still, natural light, true-to-life skin and materials. Filmed in slow motion, one smooth continuous movement."
for j in json.load(open(os.path.join(H, sys.argv[1]), encoding="utf-8")):
    if keep and j["name"] not in keep: continue
    s = j.get("seed") or random.randrange(2**48)
    try:
        fs, sec = gen.run(gen.build_video(os.path.join(H, "그림", j["name"] + ".png"), j["p"] + END, s, "fast", 720, 1280, j.get("f", 81), "lumivani/1231-01v/" + j["name"]))
        d = gen.unused(OUT, j["name"], ".mp4"); shutil.copy2(fs[0], d); r = "%s %.0f초 seed=%d f=%d" % (os.path.basename(d), sec, s, j.get("f", 81)); print(r, flush=True); open(os.path.join(OUT, "기록.txt"), "a", encoding="utf-8").write(r + "\n")
    except Exception as e: print("실패", j["name"], e, flush=True)

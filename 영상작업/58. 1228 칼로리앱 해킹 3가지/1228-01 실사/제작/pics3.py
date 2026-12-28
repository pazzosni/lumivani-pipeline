# 실사 그림 뽑기: pics.py 장수 [컷,컷]
import sys, os, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "후보"); gen.ensure_server()
END = " Real documentary footage shot on a handheld camera, natural available light, muted natural colors, imperfect framing, unretouched video frame, true-to-life materials and skin. Vertical picture. No text, no letters, no numbers, no logo anywhere."
J = [l.strip().split("|", 1) for l in open(os.path.join(H, "그림프롬프트3.txt"), encoding="utf-8") if "|" in l]; keep = sys.argv[2].split(",") if len(sys.argv) > 2 else None
for c, p in J:
    if keep and c not in keep: continue
    for i in range(int(sys.argv[1])):
        s = random.randrange(2**48); fs, sec = gen.run(gen.build_bg(p + END, s, 864, 1536, "lumivani/1228-01/" + c)); d = gen.unused(OUT, c, ".png"); shutil.copy2(fs[0], d); r = "%s %.0f초 seed=%d" % (os.path.basename(d), sec, s); print(r, flush=True); open(os.path.join(OUT, "기록.txt"), "a", encoding="utf-8").write(r + "\n")

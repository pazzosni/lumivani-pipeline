# -*- coding: utf-8 -*-
"""훅 v2 시작 그림: python hookgen.py 프롬프트.txt 장수 [컷,컷] [lora세기] [quality]
gen.py를 불러다 쓰되 공통문장의 cute·자연광 문장은 메모리에서만 무서운 문장으로 바꿈(원본 파일은 그대로). 줄 형식: 컷 | 장면"""
import sys, os, random, shutil
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "후보_훅v2"); os.makedirs(OUT, exist_ok=True)
A = sys.argv + [""] * 4; n = int(A[2]); keep = set(A[3].split(",")) - {""}; st = float(A[4] or 1); mode = "quality" if A[5] else "fast"
HEAD = "Dark suspense thriller scene from a stylized 3D animated feature film. The cat from image 1 is Lumi: an orange tabby cat character with big round amber eyes, a white muzzle, white chest and white paws, wearing a teal knitted scarf. Keep his same head shape, big round eyes, fur stripes and scarf as in image 1, but his pose and expression are completely different from image 1: he is terrified."
TAIL = "Pitch-black surroundings, about 80 percent of the background is pure black, the only light is the harsh red glow of the phone screen, hard red rim light, deep black shadows, high contrast. Lumi has two front paws and two hind paws, rounded furry paws, and one striped tail. No smile. No teeth. No blood, no human face, no string lights, no snow, no window, no text, no letters, no logo, no watermark. Vertical 9:16 composition, the scene fills the whole frame, not a character sheet."
gen.use_3d(); gen.CHARLORA = st; gen.edit_prompt = lambda who, scene: " ".join([HEAD, "Scene: " + scene, TAIL])
gen.ensure_server()
for line in open(A[1], encoding="utf-8-sig"):
    if "|" not in line or line.startswith("#"): continue
    cut, scene = [x.strip() for x in line.split("|", 1)]
    if keep and cut not in keep: continue
    for i in range(n):
        s = random.randrange(2**48)
        try:
            fs, sec = gen.run(gen.build_edit("lumi", scene, s, mode, 768, 1344, "lumivani/1223-01/" + cut))
            for f in fs:
                d = gen.unused(OUT, cut, ".png"); shutil.copy2(f, d); print("완료", os.path.basename(d), "%.1f초 seed=%d lora=%s %s" % (sec, s, st, mode), flush=True)
        except Exception as e: print("실패", cut, e, flush=True)

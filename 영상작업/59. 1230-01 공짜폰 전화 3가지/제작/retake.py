# 다시 뽑기: 여러 장을 한꺼번에 대기열에 넣는다. retake.py jobs2.json | retake.py edit
import sys, os, json, random, shutil, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); LK = threading.Lock()
END = " Real documentary footage, natural light, true-to-life skin and materials. Filmed in slow motion, one smooth continuous movement."
ED = "Remove almost all of the receipt paper strips. Leave only the black phone in the open white box and two short curled receipt strips just starting to come up out of the box. The dark wooden table around the box is clean and empty. Keep the box, phone, table, lighting and camera exactly the same. Photorealistic. No text."
def one(j):
    s = random.randrange(2**48)
    if j == "edit":
        g = gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"] = gen.upload(os.path.join(H, "그림", "h1.png")); g["positive"]["inputs"]["prompt"] = ED; g["latent"]["inputs"].update(width=768, height=1360); g["sampler"]["inputs"]["seed"] = s; g["save"]["inputs"]["filename_prefix"] = "lumivani/1230-01/h0"; out, n, x, f = "후보", "h0", ".png", 0
    else:
        n = j["name"]; f = j.get("f", 81); im = " > ".join(os.path.join(H, "그림", q + ".png") for q in j.get("img", n).split(">")); g = gen.build_video(im, j["p"] + END, s, "fast", 720, 1280, f, "lumivani/1230-01v/" + n); out, x = "후보v2", ".mp4"
    try:
        fs, sec = gen.run(g)
        with LK: d = gen.unused(os.path.join(H, out), n, x); shutil.copy2(fs[0], d); r = "%s %.0f초 seed=%d f=%d" % (os.path.basename(d), sec, s, f); print(r, flush=True); open(os.path.join(H, out, "기록.txt"), "a", encoding="utf-8").write(r + "\n")
    except Exception as e: print("실패", n, e, flush=True)
J = ["edit"] * 4 if sys.argv[1] == "edit" else json.load(open(os.path.join(H, sys.argv[1]), encoding="utf-8"))
with ThreadPoolExecutor(len(J)) as ex: list(ex.map(one, J))

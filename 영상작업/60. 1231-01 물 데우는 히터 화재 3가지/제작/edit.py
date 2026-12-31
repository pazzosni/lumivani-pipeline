# 그림 고치기: 참고 그림 1~2장으로 새 장면. edit.py edits.json 장수 [이름,이름]
import sys, os, json, random, shutil
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, r"H:\LUMIVANI\comfyui"); import gen
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "후보")
END = " Photorealistic documentary photo, natural colors, true-to-life materials and skin. No text, no letters, no logo."
def one(j):
    s = random.randrange(2**48); g = gen.load("qwen_edit_api.json"); im = [os.path.join(H, x) for x in j["img"]]; g["image1"]["inputs"]["image"] = gen.upload(im[0])
    if len(im) == 2:
        g["image2"] = {"class_type": "LoadImage", "inputs": {"image": gen.upload(im[1])}}
        for n in ("positive", "negative"): g[n]["inputs"]["image2"] = ["image2", 0]
    g["positive"]["inputs"]["prompt"] = j["p"] + END; g["latent"]["inputs"].update(width=768, height=1360); g["sampler"]["inputs"]["seed"] = s; g["save"]["inputs"]["filename_prefix"] = "lumivani/1231-01/" + j["name"]
    if j.get("q"): g["sampler"]["inputs"].update(model=["cfgnorm", 0], steps=30, cfg=4.0)
    fs, sec = gen.run(g); return j["name"], fs[0], s
J = [j for j in json.load(open(os.path.join(H, sys.argv[1]), encoding="utf-8")) if len(sys.argv) < 4 or j["name"] in sys.argv[3].split(",")] * int(sys.argv[2])
with ThreadPoolExecutor(len(J)) as ex:
    for n, f, s in ex.map(one, J): d = gen.unused(OUT, n, ".png"); shutil.copy2(f, d); r = "%s seed=%d edit" % (os.path.basename(d), s); print(r, flush=True); open(os.path.join(OUT, "기록.txt"), "a", encoding="utf-8").write(r + "\n")

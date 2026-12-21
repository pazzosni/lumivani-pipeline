# -*- coding: utf-8 -*-
"""그림 한 장(영상 마지막 프레임 등)을 구도·배경·자세는 그대로 두고 루미·바니 얼굴·몸만 3D 캐릭터시트처럼 되돌린다 (Qwen Image Edit 2511).
사용: python fixface.py 그림.png 출력폴더 이름 [-n 3] [--who both|lumi|bani] [--extra "표정·자세 설명"]"""
import argparse, os, random, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen
ap = argparse.ArgumentParser()
ap.add_argument("image"); ap.add_argument("out"); ap.add_argument("name")
ap.add_argument("-n", type=int, default=3); ap.add_argument("--who", default="both"); ap.add_argument("--extra", default="")
ap.add_argument("--size", default="768x1344")
a = ap.parse_args()
gen.use_3d()
refs = {"both": [gen.LUMI, gen.BANI], "lumi": [gen.LUMI], "bani": [gen.BANI]}[a.who]
desc = {"lumi": "The cat must look exactly like Lumi in image 2: an anthropomorphic orange tabby cat with a round head, big round amber eyes, a small white muzzle, white chest and white paws, a teal knitted scarf.",
        "bani": "The rabbit must look exactly like Bani in image %d: an anthropomorphic cream-colored rabbit with a round chubby head, long upright pink-lined ears, big round brown eyes, a tiny pink nose, soft rounded cheeks and a mustard-yellow knitted scarf."}
txt = ("Image 1 is a frame from a 3D animated cartoon. Redraw image 1 exactly: the same kitchen, the same camera angle and framing, the same positions, poses and body directions of every character, the same wooden chair in the same place, the same red tin in the same place. "
       "Do not add, remove or duplicate any character: keep exactly the same number of characters as image 1, each in the same pose. Only fix the characters so they look exactly like the cute stylized 3D cartoon characters on the reference sheets, with the same face shape, eye size, muzzle, ears, fur colour and scarf as the sheets; never realistic animals, never human-like faces. ")
if a.who in ("both", "lumi"): txt += desc["lumi"] + " "
if a.who in ("both", "bani"): txt += (desc["bani"] % (3 if a.who == "both" else 2)) + " "
txt += a.extra + " " + gen.TXT["공통_뒤"]
w, h = map(int, a.size.split("x"))
gen.ensure_server(); os.makedirs(a.out, exist_ok=True)
for i in range(a.n):
    g = gen.load("qwen_edit_api.json")
    g["image1"]["inputs"]["image"] = gen.upload(a.image)
    for k, r in enumerate(refs, 2):
        g[f"image{k}"] = {"class_type": "LoadImage", "inputs": {"image": gen.upload(r)}}
        for n in ("positive", "negative"): g[n]["inputs"][f"image{k}"] = [f"image{k}", 0]
    g["positive"]["inputs"]["prompt"] = txt
    g["latent"]["inputs"].update(width=w, height=h)
    g["sampler"]["inputs"]["seed"] = random.randrange(2**48)
    g["save"]["inputs"]["filename_prefix"] = "lumivani/fix/" + a.name
    files, sec = gen.run(g)
    for f in files:
        dst = gen.unused(a.out, a.name, os.path.splitext(f)[1]); shutil.copy2(f, dst); print("완료", dst, "%.1f초" % sec, flush=True)

# -*- coding: utf-8 -*-
"""장면 그림(image1) + 캐릭터시트(image2…)로 자유 문장 편집 (Qwen Image Edit 2511). 앞 장면과 같은 배경·구도에 캐릭터를 새 자세로 다시 그릴 때.
사용: python sceneedit.py 장면.png 출력폴더 이름 "문장" [-n 3] [--who lumi|bani|both]"""
import argparse, os, random, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen
ap = argparse.ArgumentParser()
ap.add_argument("image"); ap.add_argument("out"); ap.add_argument("name"); ap.add_argument("prompt")
ap.add_argument("-n", type=int, default=3); ap.add_argument("--who", default="lumi"); ap.add_argument("--size", default="768x1344")
a = ap.parse_args(); gen.use_3d()
refs = {"both": [gen.LUMI, gen.BANI], "lumi": [gen.LUMI], "bani": [gen.BANI]}[a.who]
w, h = map(int, a.size.split("x")); gen.ensure_server(); os.makedirs(a.out, exist_ok=True)
for i in range(a.n):
    g = gen.load("qwen_edit_api.json")
    g["image1"]["inputs"]["image"] = gen.upload(a.image)
    for k, r in enumerate(refs, 2):
        g[f"image{k}"] = {"class_type": "LoadImage", "inputs": {"image": gen.upload(r)}}
        for n in ("positive", "negative"): g[n]["inputs"][f"image{k}"] = [f"image{k}", 0]
    g["positive"]["inputs"]["prompt"] = a.prompt + " " + gen.TXT["공통_뒤"]
    g["latent"]["inputs"].update(width=w, height=h); g["sampler"]["inputs"]["seed"] = random.randrange(2**48)
    g["save"]["inputs"]["filename_prefix"] = "lumivani/scene/" + a.name
    files, sec = gen.run(g)
    for f in files:
        dst = gen.unused(a.out, a.name, os.path.splitext(f)[1]); shutil.copy2(f, dst); print("완료", dst, "%.1f초" % sec, flush=True)

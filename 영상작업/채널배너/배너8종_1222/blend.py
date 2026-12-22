# -*- coding: utf-8 -*-
"""넓힘 판의 네모 이음매를 없앤다 → 이음\\이름_NN.png. 인물은 내보낼 때 원본을 다시 얹는다.
blend.py --files 넓힘/04..png[,..] [--quality] [--denoise 1.0]"""
import os, sys, random, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_banner as mb
from extend import FILL
from PIL import Image
gen = mb.gen; OUT = os.path.join(mb.HERE, "이음")
ap = argparse.ArgumentParser(); ap.add_argument("--files"); ap.add_argument("--quality", action="store_true"); ap.add_argument("--denoise", type=float, default=1.0)
ap.add_argument("-n", type=int, default=1); ap.add_argument("--extra", default=""); a = ap.parse_args(); os.makedirs(OUT, exist_ok=True); batch = []
for f in a.files.split(","):
    name = os.path.basename(f)[:-7]; k = name[:2]
    tmp = os.path.join(mb.HERE, "넓힘", "중간", "blend_%s.png" % os.path.basename(f)[-6:-4].join([k + "_", ""])); Image.open(f).convert("RGB").save(tmp); up = gen.upload(tmp)
    for _ in range(a.n):
        g = gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"] = up; seed = random.randrange(2**48)
        g["positive"]["inputs"]["prompt"] = ("Fix the background of this picture: remove the visible rectangular patch and all straight cut lines around the characters, so that the whole background is one single "
            "continuous seamless scene with matching colors, horizon and light: " + FILL[k] + ". " + a.extra + " Keep the cat and the rabbit exactly the same, same position, same size, same faces, same scarves. "
            "Same camera and composition. No text, no letters, no logos, no border.")
        g["negative"]["inputs"]["prompt"] = "rectangular patch, seam, cut line, collage, border, text, letters, logo, extra animals, people"
        g["latent"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["image1", 0], "vae": ["vae", 0]}}
        q = g["sampler"]["inputs"]; q.update(seed=seed, denoise=a.denoise)
        if a.quality: q.update(model=["cfgnorm", 0], steps=25, cfg=4.0)
        g["save"]["inputs"]["filename_prefix"] = "lumivani/banner1222/blend" + k; batch.append((name, seed, g))
mb.submit(batch, OUT)

# -*- coding: utf-8 -*-
"""그림 한 부분을 말로 고친다. fix.py 그림.png 결과이름 "지시(영어)" [장수] → 후보\\결과이름_NN.png"""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_banner as mb
from PIL import Image
f, out, text = sys.argv[1:4]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 2; gen = mb.gen; im = Image.open(f); b = []
t = os.path.join(mb.HERE, "넓힘", "중간", "fix_%s.png" % out[:2]); im.convert("RGB").save(t); up = gen.upload(t)
for _ in range(n):
    g = gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"] = up; s = random.randrange(2**48)
    g["positive"]["inputs"]["prompt"] = text + " Keep the cat and the rabbit and everything else exactly the same, same positions, same colors, same light."
    g["latent"]["inputs"].update(width=im.width, height=im.height); g["sampler"]["inputs"]["seed"] = s
    g["save"]["inputs"]["filename_prefix"] = "lumivani/banner1222/fix" + out[:2]; b.append((out, s, g))
mb.submit(b, os.path.join(mb.HERE, os.path.dirname(out)) if os.path.dirname(out) else mb.OUT)

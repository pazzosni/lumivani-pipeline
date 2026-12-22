# -*- coding: utf-8 -*-
"""고른 그림(picks.json)을 줄여 가운데 놓고 바깥 배경을 이어 그린다. 넓은판 2112x928 → 넓힘\\이름_NN.png
picks.json: {"01_키보드산책": {"file": "후보\\\\..png", "top": 귀끝y, "bot": 목도리매듭아래y, "cx": 둘의 가운데x}} (1664x928 좌표)"""
import os, sys, json, random, argparse
from PIL import Image, ImageFilter, ImageDraw
import make_banner as mb
gen = mb.gen; HERE = mb.HERE; OUT = os.path.join(HERE, "넓힘"); TMP = os.path.join(HERE, "넓힘", "중간")
CW, CH = 2112, 928; BAND = (333, 595)   # 유튜브 안전 영역(가운데 423/1440)보다 조금 안쪽
FILL = {
 "01": "giant blank unprinted keycaps in soft cream, teal and mustard yellow, plain blurred pastel background",
 "02": "paper-craft village on the giant open blank book pages, paper houses, paper trees, paper hills and clouds",
 "03": "bright blue sky and a sea of fluffy white clouds", "04": "vast golden sunset meadow, rolling hills, orange and pink sky",
 "05": "calm dark night sea with soft teal glow, deep navy starry sky", "06": "colorful wooden toy train wagons and track, soft green toy landscape with round toy trees, sky",
 "07": "endless wooden bookshelves with plain blank book spines, wooden floor, warm lamp light", "08": "rows of empty red velvet theater seats, dim warm old theater interior"}
def place(p):
    s = min(0.66, (BAND[1] - BAND[0]) / (p["bot"] - p["top"])); s = p.get("s", s)
    x = CW / 2 - p["cx"] * s; y = BAND[0] - p["top"] * s
    return s, round(x), round(y)
def make(name, p, seed, quality):
    im = Image.open(os.path.join(HERE, p["file"])).convert("RGB"); s, x, y = place(p)
    w, h = round(im.width * s), round(im.height * s); small = im.resize((w, h), Image.LANCZOS)
    cv = Image.new("RGB", (CW, CH), (128, 128, 128)); cv.paste(small, (x, y))
    m = Image.new("L", (CW, CH), 255); e = 24
    ImageDraw.Draw(m).rectangle([x + e if x > 0 else 0, y + e if y > 0 else 0, x + w - e, (y + h - e) if y + h < CH else CH], fill=0)
    os.makedirs(TMP, exist_ok=True); k = name[:2]
    a, b = os.path.join(TMP, "ext_%s.png" % k), os.path.join(TMP, "extmask_%s.png" % k); cv.save(a); m.convert("RGB").save(b)
    g = gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"] = gen.upload(a)
    g["positive"]["inputs"]["prompt"] = ("Zoom out and outpaint: replace all of the flat gray blank area around the picture with a seamless continuation of the same scene. "
        "Continue the background naturally to the very edges of the image: " + FILL[k] + ". Same lighting, same colors, same 3D animated film style, same perspective. "
        "Keep the cat and the rabbit in the center unchanged. Do not add any other characters or animals. No visible seam, no gray, no border, no frame, no text, no letters, no logos.")
    g["negative"]["inputs"]["prompt"] = "gray area, border, frame, seam, text, letters, numbers, logo, watermark, extra animals, people"
    del g["latent"]
    g["mask"] = {"class_type": "LoadImageMask", "inputs": {"image": gen.upload(b), "channel": "red"}}
    g["enc"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["image1", 0], "vae": ["vae", 0]}}
    g["nm"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["enc", 0], "mask": ["mask", 0]}}
    q = g["sampler"]["inputs"]; q.update(latent_image=["nm", 0], seed=seed)
    if quality: q.update(model=["cfgnorm", 0], steps=25, cfg=4.0)
    g["save"]["inputs"]["filename_prefix"] = "lumivani/banner1222/ext" + k
    return g
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("-n", type=int, default=2); ap.add_argument("--quality", action="store_true"); a = ap.parse_args()
    P = json.load(open(os.path.join(HERE, "picks.json"), encoding="utf-8")); os.makedirs(OUT, exist_ok=True); batch = []
    for name, p in P.items():
        if a.only and name[:2] not in a.only.split(","): continue
        for i in range(a.n):
            seed = random.randrange(2**48); batch.append((name, seed, make(name, p, seed, a.quality)))
    mb.submit(batch, OUT)

# -*- coding: utf-8 -*-
"""고른 넓힘 판을 2배로 키우고(RealESRGAN x2plus, BSD-3) 인물 둘레 832x464 를 LoRA로 다시 또렷하게 그려 합친다 → 완성원본\\이름.png (4224x1856)
final.json: {"이름": {"ext": "넓힘/..png", "x": 인물상자 왼쪽, "y": 위 (2112x928 좌표)}}"""
import os, sys, json, random, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_banner as mb
from PIL import Image, ImageDraw, ImageFilter
gen = mb.gen; H = mb.HERE; A = os.path.join(H, "완성원본", "조각"); W0, H0 = 832, 464
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("--denoise", type=float, default=0.35); a = ap.parse_args()
    F = json.load(open(os.path.join(H, "final.json"), encoding="utf-8")); os.makedirs(A, exist_ok=True); gen.use_3d(); batch = []; names = []
    for name, f in F.items():
        if a.only and name[:2] not in a.only.split(","): continue
        k = name[:2]; t = os.path.join(H, "넓힘", "중간", "ref_%s.png" % k); Image.open(os.path.join(H, f["ext"])).convert("RGB").save(t)
        seed = random.randrange(2**48); gen.CHARLORA = 0.0; g = gen.build_edit("both", "x", seed, "quality", 1664, 928, "lumivani/banner1222/crop" + k)
        g["positive"]["inputs"]["prompt"] = " ".join([mb.HEAD.split("used as")[0].replace("Ultra-wide cinematic establishing shot", "Sharp highly detailed still"), mb.HEAD.split("background. ")[1],
            "Scene: Lumi and Bani side by side, crisp fluffy fur detail, clean big round eyes, gentle closed-mouth smiles, looking at the viewer. " + mb.SCENES.get(name, "")])
        g["negative"]["inputs"]["prompt"] = mb.NEG; gen.CHARLORA = 1.0; gen.add_charlora(g, "both"); del g["latent"]
        g["src"] = {"class_type": "LoadImage", "inputs": {"image": gen.upload(t)}}
        g["um"] = {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "RealESRGAN_x2plus.pth"}}
        g["up"] = {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["um", 0], "image": ["src", 0]}}
        g["cr"] = {"class_type": "ImageCrop", "inputs": {"image": ["up", 0], "width": W0 * 2, "height": H0 * 2, "x": f["x"] * 2, "y": f["y"] * 2}}
        g["en"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["cr", 0], "vae": ["vae", 0]}}
        g["sampler"]["inputs"].update(latent_image=["en", 0], steps=25, denoise=a.denoise)
        g["save2"] = {"class_type": "SaveImage", "inputs": {"images": ["up", 0], "filename_prefix": "lumivani/banner1222/up" + k}}
        batch.append((name, seed, g)); names.append(name)
        for q in [x for x in os.listdir(A) if x.startswith(name)]: os.replace(os.path.join(A, q), os.path.join(A, "이전_" + q))
    mb.submit(batch, A)
    for name in names:
        f = F[name]; ims = [Image.open(os.path.join(A, q)).convert("RGB") for q in sorted(os.listdir(A)) if q.startswith(name)]
        up = max(ims, key=lambda i: i.width); cr = min(ims, key=lambda i: i.width); m = Image.new("L", cr.size, 0)
        ImageDraw.Draw(m).rectangle([70, 70, cr.width - 70, cr.height - 70], fill=255); m = m.filter(ImageFilter.GaussianBlur(26))
        up.paste(cr, (f["x"] * 2, f["y"] * 2), m); up.save(os.path.join(H, "완성원본", name + ".png")); print("합침", name, up.size, flush=True)

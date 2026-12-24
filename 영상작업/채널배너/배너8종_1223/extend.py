# -*- coding: utf-8 -*-
"""고른 그림(picks.json)의 배경 넓히기. 모든 SNS 크기에 필요한 범위를 계산해 회색 캔버스에 원본을 놓고 바깥을 이어 그린다.
extend.py --plan            캔버스만 만든다 (CPU) → 넓힘\\캔버스_XX.png, plan.json
extend.py --go -n 3 [--only 01,04L]   바깥 그리기 + 원본·결과 2배 확대 (그래픽카드)"""
import os, sys, json, random, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose as C
from PIL import Image
HERE = C.HERE; D = os.path.join(HERE, "넓힘"); P = json.load(open(os.path.join(HERE, "picks.json"), encoding="utf-8")); J = lambda p: os.path.join(HERE, p)
def px(b, w, h): return [b[0] * w, b[1] * h, b[2] * w, b[3] * h]
def plan():
    os.makedirs(D, exist_ok=True); out = {}
    for k, p in P.items():
        lt = Image.open(J("글씨/" + [f for f in os.listdir(J("글씨")) if f[:2] == k][0])); base = dict(type=p["type"], letter_mul=p.get("letter_mul", 1))
        if p["type"] == "single":
            w, h = Image.open(J(p["file"])).size; L, R = px(p["L"], w, h), px(p["R"], w, h); f = C.F["유튜브"]
            lw = f["w"] * base["letter_mul"]; cl, cr = (f["L"][0], 1280 - lw / 2 - 24), (1280 + lw / 2 + 24, f["R"][2]); top, bot = min(L[1], R[1]), max(L[3], R[3])
            s = min((cl[1] - cl[0]) / (L[2] - L[0]), (cr[1] - cr[0]) / (R[2] - R[0]), 402 / (bot - top)); lc, rc = sum(cl) / 2 / s, sum(cr) / 2 / s
            mg = 90; dl = mg + lc - (L[0] + L[2]) / 2; dr = mg + rc - (R[0] + R[2]) / 2; dy = mg + 720 / s - (top + bot) / 2; W, H = 2560 / s + 2 * mg, 1440 / s + 2 * mg   # mg = 어긋남에 대비한 여유
            pcs = [dict(file=p["file"], crop=[0, 0, p["cutL"] * w, h], at=[dl, dy]), dict(file=p["file"], crop=[p["cutR"] * w, 0, w, h], at=[dr, dy])]   # 원본좌표 + at = 큰판 좌표
            out[k] = dict(size=[W, H], pieces=pcs, L=[L[0] + dl, L[1] + dy, L[2] + dl, L[3] + dy], R=[R[0] + dr, R[1] + dy, R[2] + dr, R[3] + dy], fill=p["fill"])
            print(k, "큰판 %d x %d, 유튜브 배율 %.2f" % (W, H, s)); continue
        S = dict(base)
        for q in "LR": w, h = Image.open(J(p[q]["file"])).size; S[q] = px(p[q]["box"], w, h); S["cup" + q] = [p[q].get("cup", [0, 0])[0] * w, p[q].get("cup", [0, 0])[1] * h]
        C.PLAN = {}
        for fn in C.F: C.build(k, S, fn, lt.convert("RGBA"))
        for q, n in (("L", "루미"), ("R", "바니")):
            V = C.PLAN[n]; x0, y0, x1, y1 = min(v[0] for v in V) - 80, min(v[1] for v in V) - 80, max(v[2] for v in V) + 80, max(v[3] for v in V) + 80; c = px(p[q].get("crop", [0, 0, 1, 1]), w, h)
            out[k + q] = dict(size=[x1 - x0, y1 - y0], pieces=[dict(file=p[q]["file"], crop=c, at=[-x0, -y0])], box=[S[q][0] - x0, S[q][1] - y0, S[q][2] - x0, S[q][3] - y0], cup=[S["cup" + q][0] - x0, S["cup" + q][1] - y0], fill=p[q]["fill"], who="cat" if q == "L" else "rabbit")
            print(k + q, "큰판 %d x %d" % (x1 - x0, y1 - y0))
        C.PLAN = None
    for k, o in out.items():
        W, H = o["size"]; z = (2.0e6 / (W * H)) ** .5; cw, ch = round(W * z / 16) * 16, round(H * z / 16) * 16; o["canvas"] = [cw, ch]; cv = Image.new("RGB", (cw, ch), (128, 128, 128)); zx, zy = cw / W, ch / H
        for pc in o["pieces"]:
            c = [round(v) for v in pc["crop"]]; pc["crop"] = c; im = Image.open(J(pc["file"])).convert("RGB").crop(c); cv.paste(im.resize((round(im.width * zx), round(im.height * zy)), Image.LANCZOS), (round((c[0] + pc["at"][0]) * zx), round((c[1] + pc["at"][1]) * zy)))
        cv.save(os.path.join(D, "캔버스_%s.png" % k))
    json.dump(out, open(J("plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def go(only, n, up, fix=False):
    import make_banner as mb; gen = mb.gen; mb.OUT = D; gen.ensure_server(); T = json.load(open(J("plan.json"), encoding="utf-8")); batch = []
    def scale2(g, src): g["um"] = {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "RealESRGAN_x2plus.pth"}}; g["up"] = {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["um", 0], "image": src}}
    for k, o in T.items():
        if only and not any(k.startswith(x) for x in only.split(",")): continue
        keep = "the " + o["who"] if "who" in o else "the cat and the rabbit"
        pr = ("Zoom out and outpaint: replace all of the flat gray blank area with a seamless continuation of the same scene. Continue the background naturally to the very edges of the image: " + o["fill"] +
              ". The final picture is one single photo with one continuous horizon and ground, no inner rectangle. Same lighting, same colors, same 3D animated film style, same perspective. Keep " + keep +
              " and their objects at exactly the same place and size, unchanged. Do not add any other characters or animals. No visible seam, no gray, no border, no frame, no text, no letters, no logos.")
        for _ in range(n):
            seed = random.randrange(2**48); g = gen.load("qwen_edit_api.json"); g["image1"]["inputs"]["image"] = gen.upload(os.path.join(D, "캔버스_%s.png" % k)); g["positive"]["inputs"]["prompt"] = pr
            g["latent"]["inputs"].update(width=o["canvas"][0], height=o["canvas"][1]); g["sampler"]["inputs"]["seed"] = seed; 
            if fix:   # 원본 자리는 고정하고 바깥만 그린다 (모델이 인물을 키우거나 옮기는 장면용)
                import numpy as np; from PIL import ImageFilter
                cv = Image.open(os.path.join(D, "캔버스_%s.png" % k)).convert("RGB"); a = np.asarray(cv).astype(int); gray = Image.fromarray(((abs(a - 128).max(2) < 3) * 255).astype("uint8")).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9 + 24)); mp = os.path.join(D, "마스크_%s.png" % k); gray.convert("RGB").save(mp)
                g["mask"] = {"class_type": "LoadImageMask", "inputs": {"image": gen.upload(mp), "channel": "red"}}; g["enc"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["image1", 0], "vae": ["vae", 0]}}
                g["nm"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["enc", 0], "mask": ["mask", 0]}}; g["sampler"]["inputs"].update(latent_image=["nm", 0]); del g["latent"]
            scale2(g, ["decode", 0]); g["save"]["inputs"].update(images=["up", 0], filename_prefix="lumivani/banner1223/ext" + k); batch.append((k, seed, g))
    if up:
        for f in sorted({pc["file"] for k, o in T.items() if not only or any(k.startswith(x) for x in only.split(",")) for pc in o["pieces"]}):
            b = os.path.basename(f)[:-4]
            if os.path.exists(os.path.join(D, b + "_x2_01.png")): continue
            g = {"src": {"class_type": "LoadImage", "inputs": {"image": gen.upload(J(f))}}}; scale2(g, ["src", 0]); g["save"] = {"class_type": "SaveImage", "inputs": {"images": ["up", 0], "filename_prefix": "lumivani/banner1223/x2"}}; batch.append((b + "_x2", 0, g))
    mb.submit(batch)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--plan", action="store_true"); ap.add_argument("--go", action="store_true"); ap.add_argument("--fix", action="store_true"); ap.add_argument("--only"); ap.add_argument("-n", type=int, default=3); a = ap.parse_args()
    if a.plan: plan()
    if a.go: go(a.only, a.n, True, a.fix)

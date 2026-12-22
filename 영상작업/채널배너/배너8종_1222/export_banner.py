# -*- coding: utf-8 -*-
"""넓힘 판 → 마스터(3277x1440) → 유튜브/페이스북/틱톡, 글자없음/이름있음. final.json: {"이름": {"ext": "넓힘\\\\..png", "cy": 세로이동, "text": "색"}}"""
import os, sys, json, argparse
import numpy as np, torch
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from extend import place, CW, CH, HERE
COMFY = r"D:\AI\ComfyUI_windows_portable\ComfyUI"
FONT = r"H:\LUMIVANI\영상작업\fonts\Inter-ExtraBold.otf"; KR = r"C:\Windows\Fonts\malgunbd.ttf"
K = 1440 / CH; MW = round(CW * K); DST = {"글자없음": os.path.join(HERE, "글자없음"), "이름있음": os.path.join(HERE, "이름있음")}
_m = None
def up2(im):   # RealESRGAN x2plus (BSD-3). CPU로 돌려 그래픽카드를 쓰는 작업을 방해하지 않는다
    global _m
    from spandrel import ModelLoader
    if _m is None: _m = ModelLoader(device="cpu").load_from_file(os.path.join(COMFY, "models", "upscale_models", "RealESRGAN_x2plus.pth")).eval()
    t = torch.from_numpy(np.asarray(im)).float().permute(2, 0, 1)[None] / 255; H, W = t.shape[2:]; out = torch.zeros(1, 3, H * 2, W * 2); T, P = 352, 16
    with torch.no_grad():
        for y in range(0, H, T):
            for x in range(0, W, T):
                y0, x0, y1, x1 = max(0, y - P), max(0, x - P), min(H, y + T + P), min(W, x + T + P)
                r = _m(t[:, :, y0:y1, x0:x1]); yy, xx = min(H, y + T), min(W, x + T)
                out[:, :, y*2:yy*2, x*2:xx*2] = r[:, :, (y-y0)*2:(yy-y0)*2, (x-x0)*2:(xx-x0)*2]
    return Image.fromarray((out[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255).round().astype("uint8"))
def master(name, p, ext):
    im = up2(Image.open(os.path.join(HERE, ext)).convert("RGB")).resize((MW, 1440), Image.LANCZOS)
    src = Image.open(os.path.join(HERE, p["file"])).convert("RGB"); s, x, y = place(p)
    w, h = round(src.width * s * K), round(src.height * s * K); X, Y = round(x * K), round(y * K)
    src = src.resize((w, h), Image.LANCZOS); m = Image.new("L", (MW, 1440), 0); e = 75   # 원본 해상도의 인물 부분을 부드러운 경계로 덮는다
    ImageDraw.Draw(m).rectangle([X + e, Y + e, X + w - e, Y + h - e if Y + h < 1440 else 1440], fill=255); m = m.filter(ImageFilter.GaussianBlur(16))
    top = im.copy(); top.paste(src, (X, Y)); return Image.composite(top, im, m)
def name_text(im, x, cy, w, fill, edge):
    d = ImageDraw.Draw(im); size = 40
    while d.textlength("LUMIVANI", font=ImageFont.truetype(FONT, size)) < w: size += 1
    f = ImageFont.truetype(FONT, size); sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x, cy + 6), "LUMIVANI", font=f, anchor="lm", fill=(0, 0, 0, 120)); sh = sh.filter(ImageFilter.GaussianBlur(9))
    im = Image.alpha_composite(im.convert("RGBA"), sh).convert("RGB")
    ImageDraw.Draw(im).text((x, cy), "LUMIVANI", font=f, anchor="lm", fill=fill, stroke_width=7, stroke_fill=edge); return im
def cuts(b):   # b = 2560x1440
    fb = b.resize((1640, 922), Image.LANCZOS).crop((0, 101, 1640, 821)); return {"유튜브_2560x1440": b, "페이스북_1640x720": fb, "틱톡_1920x1080": b.resize((1920, 1080), Image.LANCZOS)}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); a = ap.parse_args(); torch.set_num_threads(12)
    P = json.load(open(os.path.join(HERE, "picks.json"), encoding="utf-8")); F = json.load(open(os.path.join(HERE, "final.json"), encoding="utf-8"))
    for d in DST.values(): os.makedirs(d, exist_ok=True)
    os.makedirs(os.path.join(HERE, "마스터"), exist_ok=True)
    for name, f in F.items():
        if a.only and name[:2] not in a.only.split(","): continue
        M = master(name, P[name], f["ext"]); M.save(os.path.join(HERE, "마스터", name + ".png")); c = MW // 2
        plain = M.crop((c - 1280, 0, c + 1280, 1440)); sh = f.get("shift", 340); b = M.crop((c - 1280 + sh, 0, c + 1280 + sh, 1440))
        tx = 1280 - sh + f.get("half", 270) + 40; b = name_text(b, tx, f.get("ty", 720), 2040 - tx, f.get("fill", "#FFFFFF"), f.get("edge", "#1F4E57"))
        for kind, base in (("글자없음", plain), ("이름있음", b)):
            for k, im in cuts(base).items():
                q = os.path.join(DST[kind], "%s_%s.png" % (name, k)); im.save(q, optimize=True)
                if k[0] == "유" and os.path.getsize(q) > 6_000_000: os.remove(q); q = q[:-4] + ".jpg"; im.save(q, quality=95, subsampling=0)
                print(os.path.basename(q), kind, im.size, "%.2fMB" % (os.path.getsize(q) / 1e6), flush=True)

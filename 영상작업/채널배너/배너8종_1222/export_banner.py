# -*- coding: utf-8 -*-
"""완성원본(4224x1856) → 유튜브/페이스북/틱톡, 글자없음/이름있음."""
import os, sys, json, argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_banner import HERE
COMFY = r"D:\AI\ComfyUI_windows_portable\ComfyUI"
FONT = r"H:\LUMIVANI\영상작업\fonts\Inter-ExtraBold.otf"; KR = r"C:\Windows\Fonts\malgunbd.ttf"
K = 1440 / 928; DST = {"글자없음": os.path.join(HERE, "글자없음"), "이름있음": os.path.join(HERE, "이름있음")}
def frame(M, f, shift):
    """완성원본(4224x1856)에서 2560x1440 을 잘라 낸다. top/bot/cx = 귀 끝/목도리 끝/둘의 가운데 (2112x928 좌표). shift = 인물을 왼쪽으로 보낼 양(px)"""
    z = f.get("zoom") or max(1.0, min(1.4, 385 / ((f["bot"] - f["top"]) * K))); k = z * K / 2
    w, h = 2560 / k, 1440 / k; cy = (f["top"] + f["bot"]); x = f["cx"] * 2 + shift / k - w / 2; y = cy - h / 2
    x = min(max(x, 0), M.width - w); y = min(max(y, 0), M.height - h)
    box = lambda px, py: (round((px * 2 - x) * k), round((py * 2 - y) * k))
    return M.resize((2560, 1440), Image.LANCZOS, box=(x, y, x + w, y + h)), box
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
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); a = ap.parse_args()
    P = json.load(open(os.path.join(HERE, "picks.json"), encoding="utf-8")); F = json.load(open(os.path.join(HERE, "final.json"), encoding="utf-8"))
    for d in DST.values(): os.makedirs(d, exist_ok=True)
    for name, f in F.items():
        if a.only and name[:2] not in a.only.split(","): continue
        M = Image.open(os.path.join(HERE, "완성원본", name + ".png")).convert("RGB")
        plain, bx = frame(M, f, 0); b, by = frame(M, f, f.get("shift", 400)); half = f["half"]
        for t, q in (("글자없음", bx), ("이름있음", by)): print(name, t, "인물", q(f["cx"] - half, f["top"]), q(f["cx"] + half, f["bot"]), "안전 508~2052 x 509~931", flush=True)
        tx = by(f["cx"] + half, 0)[0] + 50; b = name_text(b, tx, f.get("ty", 720), min(2030 - tx, 760), f.get("fill", "#FFFFFF"), f.get("edge", "#1F4E57"))
        for kind, base in (("글자없음", plain), ("이름있음", b)):
            for k, im in cuts(base).items():
                q = os.path.join(DST[kind], "%s_%s.png" % (name, k)); im.save(q, optimize=True)
                if k[0] == "유" and os.path.getsize(q) > 6_000_000: os.remove(q); q = q[:-4] + ".jpg"; im.save(q, quality=95, subsampling=0)
                print(os.path.basename(q), kind, im.size, "%.2fMB" % (os.path.getsize(q) / 1e6), flush=True)

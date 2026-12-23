# -*- coding: utf-8 -*-
"""검사용 그림: 검사_크기별.jpg (안전 영역 초록, 인물 상자 주황·노랑, 글씨 하늘, 자르는 선·프로필 자리 빨강), 검사_유튜브띠400.png (폭 400px 실제 크기)
사용: preview.py 결과폴더"""
import os, sys, glob, json
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compose import F, HERE
out = os.path.join(HERE, sys.argv[1]); B = json.load(open(os.path.join(out, "상자.json"), encoding="utf-8")); fo = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", s)
def op(key, fn): return Image.open(glob.glob(os.path.join(out, "인스타_이어붙인모습" if fn == "인스타" else fn, key + "_*"))[0]).convert("RGB")
R = 360; ws = [round(F[f]["size"][0] * R / F[f]["size"][1]) for f in F]; G = 14; o = Image.new("RGB", (sum(ws) + G * 5, 60 + len(B) * (R + 50)), "white"); d = ImageDraw.Draw(o)
band = Image.new("RGB", (860, 10 + (len(B) + 1) // 2 * 100), "white"); bd = ImageDraw.Draw(band)
for i, (key, bx) in enumerate(B.items()):
    x = G; y = 60 + i * (R + 50); d.text((G, y - 42), key, font=fo(26), fill="#111")
    for fn, w in zip(F, ws):
        f = F[fn]; im = op(key, fn)
        if fn == "유튜브": t = im.crop((0, 509, 2560, 931)).resize((400, 66), Image.LANCZOS); px, py = 10 + i % 2 * 430, 10 + i // 2 * 100; band.paste(t, (px, py)); bd.text((px, py + 68), key, font=fo(14), fill="#111")
        g = ImageDraw.Draw(im); lw = max(3, round(im.height / 240))
        g.rectangle(f["safe"], outline="#19e34a", width=lw)
        for n, c in (("L", "#ff7a00"), ("R", "#ffd600"), ("T", "#27c4ff")): g.rectangle(bx[fn][n], outline=c, width=lw)
        for c in f.get("cuts", ()): g.line([(c, 0), (c, im.height)], fill="red", width=lw)
        if "avoid" in f: g.rectangle(f["avoid"], outline="red", width=lw)
        o.paste(im.resize((w, R), Image.LANCZOS), (x, y)); x += w + G
o.save(os.path.join(out, "검사_크기별.jpg"), quality=90); band.save(os.path.join(out, "검사_유튜브띠400.png"))

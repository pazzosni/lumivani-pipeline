# 완성본 실제 프레임으로 장면표(장면마다 1장, 시각+자막)와 첫 3초 표 만들기: sheet4.py 영상 나갈폴더
import sys, io, json, subprocess, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
v, out = sys.argv[1:3]; L = json.load(open("timeline.json", encoding="utf-8"))["lines"]; F = lambda s: ImageFont.truetype("../../fonts/Inter-Bold.otf", s)
def g(t): return Image.open(io.BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", v, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout)).convert("RGB")
def cap(t):
    r = ""
    for l in L:
        for c in l["caps"]:
            if c[1] <= t + .001: r = c[0].replace("*", "")
    return r or L[0]["caps"][0][0].replace("*", "")
def make(ts, n, wd, name):
    with ThreadPoolExecutor(6) as ex: im = list(ex.map(g, ts))
    h = wd * 16 // 9; S = Image.new("RGB", ((wd + 8) * n, (h + 84) * -(-len(ts) // n)), (18, 18, 22)); d = ImageDraw.Draw(S)
    for i, (a, t) in enumerate(zip(im, ts)): x, y = i % n * (wd + 8) + 4, i // n * (h + 84); d.text((x + 6, y + 6), f"{t:.2f}s", (255, 222, 40), F(28)); d.text((x + 6, y + 42), cap(t), (255, 255, 255), F(26)); S.paste(a.resize((wd, h), Image.LANCZOS), (x, y + 80))
    S.save(os.path.join(out, name), quality=90)
make([1.6, 6.6, 10.6, 12.3, 17.9, 19.6, 23.8, 24.8, 27.2, 31.2, 34.2, 38.8, 42.2], 5, 420, "scenes.jpg")
make([0, .3, .6, .8, 1, 1.4, 1.8, 2, 2.5, 3], 5, 420, "hook.jpg")

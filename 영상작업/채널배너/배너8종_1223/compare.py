# -*- coding: utf-8 -*-
"""비교A_8종.jpg (유튜브 가운데 띠), 비교B_SNS별.jpg (SNS마다 실제로 보이는 모습)"""
import os, glob
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); fo = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", s)
T = {"01": "겨울 부엌", "02": "눈 오는 언덕", "03": "영상 작업실", "04": "옆집 단면", "05": "종이컵 전화", "06": "낮과 밤", "07": "바다와 우주", "08": "추격전"}
op = lambda d, k: Image.open(glob.glob(os.path.join(H, "완성", d, k + "_*"))[0]).convert("RGB")
def save(o, n):
    q = 92; p = os.path.join(H, n); o.save(p, quality=q)
    while os.path.getsize(p) > 2_900_000: q -= 4; o.save(p, quality=q)
    print(n, o.size, q, os.path.getsize(p))
w, h, G = 1544, 423, 24; o = Image.new("RGB", (w * 2 + G * 3, 80 + 4 * (h + 80)), "white"); d = ImageDraw.Draw(o); d.text((G, 16), "LUMIVANI 새 배너 8종 (유튜브 휴대폰에서 보이는 가운데 띠)", font=fo(38), fill="#222")
for i, (k, t) in enumerate(T.items()): x, y = G + i % 2 * (w + G), 80 + i // 2 * (h + 80); d.text((x, y + 6), "%d. %s" % (int(k), t), font=fo(40), fill="#111"); o.paste(op("유튜브", k).crop((508, 509, 2052, 931)), (x, y + 64))
save(o, "비교A_8종.jpg")
N = ["유튜브 PC 띠", "유튜브 휴대폰 띠", "페이스북 PC", "페이스북 휴대폰", "틱톡 띠 (가정)", "인스타 게시물 3칸"]; R = 250; rows = []
for k in T:
    y, f, t, s = op("유튜브", k), op("페이스북", k), op("틱톡", k), op("인스타_이어붙인모습", k); g = Image.new("RGB", (3280, 1440), "white")
    for i in range(3): g.paste(s.crop((i * 1080, 0, i * 1080 + 1080, 1440)), (i * 1100, 0))
    rows.append([v.resize((round(v.width * R / v.height), R), Image.LANCZOS) for v in (y.crop((0, 509, 2560, 931)), y.crop((508, 509, 2052, 931)), f.crop((0, 48, 1640, 672)), f.crop((180, 0, 1460, 720)), t.crop((0, 197, 1920, 883)), g)])
ws = [v.width for v in rows[0]]; o = Image.new("RGB", (260 + sum(ws) + G * 6, 80 + 8 * (R + 18)), "white"); d = ImageDraw.Draw(o); x = 260
for a, n in zip(ws, N): d.text((x, 26), n, font=fo(32), fill="#222"); x += a + G
for i, (k, t) in enumerate(T.items()):
    yy = 80 + i * (R + 18); d.text((12, yy + R // 2 - 20), "%d. %s" % (int(k), t), font=fo(32), fill="#111"); x = 260
    for v in rows[i]: o.paste(v, (x, yy)); x += v.width + G
save(o, "비교B_SNS별.jpg")

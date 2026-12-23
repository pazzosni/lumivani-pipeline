# -*- coding: utf-8 -*-
"""비교 그림 2장: 비교1_8종.jpg(번호·이름), 비교2_잘린모습.jpg(기기별로 보이는 부분). 이름있음 판 기준"""
import os, glob
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); F = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", s)
T = {"01": "키보드 산책", "02": "팝업북 마을", "03": "종이비행기", "04": "캠핑카 지붕", "05": "종이배 밤바다", "06": "장난감 기차", "07": "끝없는 책장", "08": "극장 팝콘"}
def op(kind, k, p): return Image.open(glob.glob(os.path.join(H, kind, "%s_*_%s_*.*" % (k, p)))[0]).convert("RGB")
W, h, G = 960, 540, 24; o = Image.new("RGB", (W * 4 + G * 5, 90 + (h * 2 + 90) * 2), "white"); d = ImageDraw.Draw(o)
d.text((G, 20), "LUMIVANI 채널 배너 8종 (유튜브 크기 2560x1440, 위: 글자 없음 / 아래: 이름 있음)", font=F(38), fill="#222")
for i, (k, t) in enumerate(T.items()):
    x, y = G + i % 4 * (W + G), 90 + i // 4 * (h * 2 + 90); d.text((x, y), "%d. %s" % (int(k), t), font=F(40), fill="#111")
    for j, q in enumerate(("글자없음", "이름있음")): o.paste(op(q, k, "유튜브").resize((W, h), Image.LANCZOS), (x, y + 60 + j * (h + 8)))
o.save(os.path.join(H, "비교1_8종.jpg"), quality=90)
def views(q, k):
    y, f, t = op(q, k, "유튜브"), op(q, k, "페이스북"), op(q, k, "틱톡")
    return [y.crop((0, 509, 2560, 931)), y.crop((508, 509, 2052, 931)), f.crop((0, 48, 1640, 672)), f.crop((180, 0, 1460, 720)), t.crop((0, 197, 1920, 883))]
N = ["유튜브 PC 띠 (2560x423)", "유튜브 휴대폰 띠 (1544x423)", "페이스북 PC (1640x624)", "페이스북 휴대폰 (1280x720)", "틱톡 띠 (1920x686, 가정)"]; R = 210
ws = [round(v.width * R / v.height) for v in views("이름있음", "01")] if glob.glob(os.path.join(H, "이름있음", "01_*")) else [1270, 767, 552, 373, 588]
for q, out in (("이름있음", "비교2_잘린모습.jpg"), ("글자없음", "비교3_잘린모습_글자없음.jpg")):
    o = Image.new("RGB", (240 + sum(ws) + G * 6, 80 + 8 * (R + 16)), "white"); d = ImageDraw.Draw(o); x = 240
    for w, n in zip(ws, N): d.text((x, 30), n, font=F(28), fill="#222"); x += w + G
    for i, (k, t) in enumerate(T.items()):
        y = 80 + i * (R + 16); d.text((12, y + 80), "%d. %s" % (int(k), t), font=F(30), fill="#111"); x = 240
        for w, v in zip(ws, views(q, k)): o.paste(v.resize((w, R), Image.LANCZOS), (x, y)); x += w + G
    o.save(os.path.join(H, out), quality=90)

# -*- coding: utf-8 -*-
"""make_thumb_1207.py — 1208-01 썸네일(1080x1920)
새 포맷(오너 12/6): 맨 위 라벨(SECURITY ALERT) + 큰 글자 2줄(한 줄만 노랑) + 장면 하나 + 아래 "DO THESE 3 THINGS!"
글자·핵심 그림은 가운데 1080x1440 안(인스타 격자는 위아래 240씩 잘림)
사용법(편 폴더):  python make_thumb_1207.py            → 1208-01_thumb.jpg
                  python make_thumb_1207.py n1 0.45   → 다른 그림 / 세로 중심
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
EP = "1208-01"
W, H = 1080, 1920
LABEL = "SECURITY ALERT"
LINES = [("WHATSAPP LOCKOUT?", (255, 255, 255)), ("OLD iPHONE = AT RISK", (255, 214, 0))]
BOTTOM = "DO THESE 3 THINGS!"
SAFE_TOP, SAFE_BOT = 240, 1680
TEXT_H = 400
SRC = sys.argv[1] if len(sys.argv) > 1 else "n2"
CY = float(sys.argv[2]) if len(sys.argv) > 2 else 0.62

def fp():
    for d in [os.path.join(UP, "fonts"), os.path.join(HERE, "fonts"), r"C:\Windows\Fonts"]:
        p = os.path.join(d, "Inter-ExtraBold.otf")
        if os.path.exists(p): return p
    raise FileNotFoundError("Inter-ExtraBold.otf 없음")

def pill(text, size, fill, fg):
    f = ImageFont.truetype(fp(), size * 3); tw = f.getlength(text); bw, bh = int(tw + size * 3 * 1.2), int(size * 3 * 1.7)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=bh // 2, fill=fill, outline=(0, 0, 0), width=12)
    b = d.textbbox((0, 0), text, font=f); d.text(((bw - b[0] - b[2]) / 2, (bh - b[1] - b[3]) / 2), text, font=f, fill=fg)
    return im.resize((bw // 3, bh // 3), Image.LANCZOS)

def main():
    p = next((os.path.join(HERE, f"{EP}_{SRC}{e}") for e in (".jpg", ".png") if os.path.exists(os.path.join(HERE, f"{EP}_{SRC}{e}"))), None)
    if not p: raise FileNotFoundError(f"{EP}_{SRC}.jpg 없음")
    im = Image.open(p).convert("RGB")
    out = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    top = SAFE_TOP + TEXT_H; area_h = H - top
    sc = W / im.width * 1.12; iw, ih = int(im.width * sc), int(im.height * sc)
    big = im.resize((iw, ih), Image.LANCZOS); x0 = (iw - W) // 2
    y0 = int(min(max(ih * CY - area_h / 2, 0), ih - area_h))
    out.paste(big.crop((x0, y0, x0 + W, y0 + area_h)), (0, top))
    d = ImageDraw.Draw(out)
    lab = pill(LABEL, 46, (232, 52, 52), (255, 255, 255)); out.alpha_composite(lab, ((W - lab.width) // 2, SAFE_TOP + 18))
    size = 104; f = ImageFont.truetype(fp(), size)
    while max(f.getlength(t) for t, _ in LINES) > W - 60: size -= 2; f = ImageFont.truetype(fp(), size)
    lh = int(size * 1.2); y = SAFE_TOP + 18 + lab.height + 26
    for t, col in LINES:
        d.text(((W - f.getlength(t)) / 2, y), t, font=f, fill=col); y += lh
    bt = pill(BOTTOM, 58, (255, 214, 0), (0, 0, 0)); out.alpha_composite(bt, ((W - bt.width) // 2, SAFE_BOT - bt.height - 40))
    o = os.path.join(HERE, f"{EP}_thumb.jpg"); out.convert("RGB").save(o, quality=93)
    print("OK", o, "글자 크기", size)

if __name__ == "__main__":
    main()

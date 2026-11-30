# -*- coding: utf-8 -*-
"""make_thumb_1112.py — 1112-01 썸네일(1080x1920) 만들기
규칙(claude/LUMIVANI_썸네일_규칙_1112.md): 큰 글자 2줄(한 줄만 노랑) + 가장 센 장면 하나를 크게 + 방법 3가지는 적지 않음
글자·핵심 그림은 가운데 1080x1440 안(인스타 격자는 위아래 240씩 잘림)
사용법(편 폴더):  python make_thumb_1112.py            → 1112-01_thumb.jpg
                  python make_thumb_1112.py hcub 0.50   → 다른 그림 / 세로 중심(0~1)을 바꿔서
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
EP = "1112-01"
W, H = 1080, 1920
LINES = [("SOMEONE IS SHOPPING", (255, 255, 255)), ("WITH YOUR ACCOUNT", (255, 214, 0))]
SAFE_TOP = 240                      # 인스타 격자에서 잘리는 위쪽
TEXT_H = 330                        # 글자 띠 높이(검은 바탕)
SRC = sys.argv[1] if len(sys.argv) > 1 else "hcu"
CY = float(sys.argv[2]) if len(sys.argv) > 2 else 0.50      # 원본 그림에서 가운데로 삼을 세로 위치

def font_path():
    for d in [os.path.join(UP, "fonts"), os.path.join(HERE, "fonts"), "/usr/share/fonts/opentype/inter", r"C:\Windows\Fonts"]:
        p = os.path.join(d, "Inter-ExtraBold.otf")
        if os.path.exists(p): return p
    raise FileNotFoundError("Inter-ExtraBold.otf 없음 — 영상작업\\fonts 확인")

def main():
    for ext in (".jpg", ".png"):
        p = os.path.join(HERE, f"{EP}_{SRC}{ext}")
        if os.path.exists(p): break
    else:
        raise FileNotFoundError(f"{EP}_{SRC}.jpg 없음")
    im = Image.open(p).convert("RGB")
    out = Image.new("RGB", (W, H), (0, 0, 0))
    # 그림: 글자 띠 아래를 꽉 채움(가로 맞춤, 세로는 CY 기준으로 자름)
    area_h = H - (SAFE_TOP + TEXT_H)
    ZOOM = 1.12                                   # 주인공이 더 크게 보이도록 살짝 확대(가로 가운데 기준)
    sc = W / im.width * ZOOM; iw, ih = int(im.width * sc), int(im.height * sc)
    big = im.resize((iw, ih), Image.LANCZOS)
    x0 = (iw - W) // 2
    y0 = int(min(max(ih * CY - area_h / 2, 0), ih - area_h))
    out.paste(big.crop((x0, y0, x0 + W, y0 + area_h)), (0, SAFE_TOP + TEXT_H))
    # 위쪽 잘리는 자리에는 그림 윗부분을 어둡게 깔아 빈 검은 띠로 보이지 않게 함
    d = ImageDraw.Draw(out)
    size = 104; f = ImageFont.truetype(font_path(), size)
    while max(f.getlength(t) for t, _ in LINES) > W - 70: size -= 2; f = ImageFont.truetype(font_path(), size)
    lh = int(size * 1.22); y = SAFE_TOP + (TEXT_H - lh * len(LINES)) / 2
    for t, col in LINES:
        d.text(((W - f.getlength(t)) / 2, y), t, font=f, fill=col); y += lh
    o = os.path.join(HERE, f"{EP}_thumb.jpg"); out.save(o, quality=93)
    print("OK", o, "글자 크기", size)

if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""릴스 그림을 인스타 카드뉴스(4:5, 1080x1350)로 바꾸는 스크립트.
참고: jb.ai.daily 릴스(2026-12) 구성 = 커버 → 본문 → 정리/CTA, 4:5, 커버는 후킹 헤드라인 2줄 + 키워드 강조색.
쓰는 법: python make_cardnews.py 카드뉴스설정.json
설정 파일 예시는 1215-01_cardnews.json 참고. 이미지 경로는 설정 파일 위치 기준."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
FONT_DIRS = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"),
             r"H:\LUMIVANI\영상작업\fonts", "/usr/share/fonts/opentype/inter"]
YELLOW, RED, WHITE, BLACK = (255, 214, 0), (230, 40, 40), (255, 255, 255), (0, 0, 0)


def font(size):
    for d in FONT_DIRS:
        p = os.path.join(d, "Inter-ExtraBold.otf")
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise SystemExit("Inter-ExtraBold.otf 폰트를 찾지 못했습니다 (fonts 폴더에 넣어 주세요)")


def crop45(path, focus):
    """세로 그림(9:16)을 4:5로 자름. focus = 잘라낼 창의 세로 위치(0=맨 위, 1=맨 아래)"""
    im = Image.open(path).convert("RGB")
    k = W / im.width
    im = im.resize((W, round(im.height * k)), Image.LANCZOS)
    y = round((im.height - H) * focus)
    return im.crop((0, y, W, y + H)).convert("RGBA")


def shade(im, top=520, bottom=0, strength=200):
    g = Image.new("L", (1, H))
    for y in range(H):
        a = 0
        if y < top: a = max(a, strength * (1 - y / top))
        if bottom and y > H - bottom: a = max(a, strength * (y - (H - bottom)) / bottom)
        g.putpixel((0, y), int(a))
    s = Image.new("RGBA", (W, H), (0, 0, 0, 255)); s.putalpha(g.resize((W, H)))
    im.alpha_composite(s)


def text_line(d, t, y, color, max_size=104, max_w=W - 110, stroke=8):
    z = max_size; f = font(z)
    while f.getlength(t) > max_w and z > 30:
        z -= 2; f = font(z)
    b = d.textbbox((0, 0), t, font=f)
    d.text(((W - b[0] - b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=f, fill=color,
           stroke_width=stroke, stroke_fill=BLACK)
    return b[3] - b[1]


def pill(im, t, y, bg, fg=WHITE, size=44):
    f = font(size); d = ImageDraw.Draw(im)
    tw = f.getlength(t); pw, ph = tw + size * 1.2, size * 1.7
    x0 = (W - pw) / 2
    d.rounded_rectangle((x0, y - ph / 2, x0 + pw, y + ph / 2), radius=ph / 2, fill=bg)
    b = d.textbbox((0, 0), t, font=f)
    d.text(((W - b[0] - b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=f, fill=fg)


def page_no(im, i, n):
    f = font(30); d = ImageDraw.Draw(im); t = f"{i}/{n}"
    d.rounded_rectangle((W - 120, 34, W - 34, 84), radius=25, fill=(0, 0, 0, 150))
    b = d.textbbox((0, 0), t, font=f)
    d.text((W - 77 - (b[0] + b[2]) / 2, 59 - (b[1] + b[3]) / 2), t, font=f, fill=WHITE)


def build(cfg_path):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(cfg_path))
    out = os.path.join(base, cfg.get("out", "cardnews"))
    os.makedirs(out, exist_ok=True)
    slides = cfg["slides"]; n = len(slides)
    for i, s in enumerate(slides, 1):
        im = crop45(os.path.join(base, s["image"]), s.get("focus", 0.5))
        shade(im, top=s.get("shade_top", 560), bottom=s.get("shade_bottom", 0))
        d = ImageDraw.Draw(im)
        y = 120
        if s.get("pill"):
            pill(im, s["pill"], y, RED if s.get("pill_color") != "yellow" else YELLOW,
                 BLACK if s.get("pill_color") == "yellow" else WHITE); y += 115
        for line in s.get("lines", []):  # [글자, "white"|"yellow", 크기]
            t, c = line[0], YELLOW if line[1] == "yellow" else WHITE
            h = text_line(d, t, y, c, line[2] if len(line) > 2 else 96)
            y += h + 34
        if s.get("bottom"):
            pill(im, s["bottom"], H - 110, YELLOW, BLACK, 46)
        if s.get("source"):
            f = font(26); b = d.textbbox((0, 0), s["source"], font=f)
            d.text(((W - b[2]) / 2, H - 48), s["source"], font=f, fill=(235, 235, 235),
                   stroke_width=3, stroke_fill=BLACK)
        page_no(im, i, n)
        p = os.path.join(out, f"{cfg['episode']}_card{i}.jpg")
        im.convert("RGB").save(p, quality=93)
        print("저장:", p)


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "카드뉴스설정.json")

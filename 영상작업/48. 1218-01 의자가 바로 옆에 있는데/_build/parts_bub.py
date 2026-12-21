def bubble(bw, bh, tip, cx, cy, content):
    s = 2; pad = 30
    x0 = min(cx - bw / 2, tip[0]) - pad; y0 = min(cy - bh / 2, tip[1]) - pad
    x1 = max(cx + bw / 2, tip[0]) + pad; y1 = max(cy + bh / 2, tip[1]) + pad
    im = Image.new("RGBA", (int((x1 - x0) * s), int((y1 - y0) * s)), (0, 0, 0, 0))
    L = lambda x, y: ((x - x0) * s, (y - y0) * s)
    bx0, by0 = L(cx - bw / 2, cy - bh / 2); bx1, by1 = L(cx + bw / 2, cy + bh / 2); r = min(bw, bh) * .38 * s
    tp = L(*tip); c = L(cx, cy)                # 꼬리 밑동: 칸 가운데→꼬리 끝 방향의 가장자리 근처, 폭 46
    ang = math.atan2(tp[1] - c[1], tp[0] - c[0]); nx, ny = -math.sin(ang), math.cos(ang)
    bdx, bdy = math.cos(ang) * min(bw, bh) * .28 * s, math.sin(ang) * min(bw, bh) * .28 * s
    base_ = (c[0] + bdx, c[1] + bdy); hw = 23 * s
    tri = [(base_[0] + nx * hw, base_[1] + ny * hw), tp, (base_[0] - nx * hw, base_[1] - ny * hw)]
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)          # 그림자
    d.rounded_rectangle((bx0, by0 + 6 * s, bx1, by1 + 6 * s), radius=r, fill=(0, 0, 0, 80)); d.polygon([(p[0], p[1] + 6 * s) for p in tri], fill=(0, 0, 0, 80))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8 * s)))
    d = ImageDraw.Draw(im); ow = 5 * s; ink = (40, 34, 30, 255)
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=r, fill=ink); d.polygon(tri, fill=ink)
    # 꼬리 테두리: 같은 삼각형을 안쪽으로 줄여 흰색
    tri_in = [(base_[0] + nx * (hw - ow) - math.cos(ang) * ow * 2, base_[1] + ny * (hw - ow) - math.sin(ang) * ow * 2),
              (tp[0] - math.cos(ang) * ow * 2.2, tp[1] - math.sin(ang) * ow * 2.2),
              (base_[0] - nx * (hw - ow) - math.cos(ang) * ow * 2, base_[1] - ny * (hw - ow) - math.sin(ang) * ow * 2)]
    d.rounded_rectangle((bx0 + ow, by0 + ow, bx1 - ow, by1 - ow), radius=r - ow, fill="white"); d.polygon(tri_in, fill="white")
    content(im, d, c, s)
    im = im.resize((im.width // s, im.height // s), Image.LANCZOS)
    return im, (tip[0] - x0, tip[1] - y0), (x0, y0)

def emoji(ch, size):
    def draw(im, d, c, s):
        f = ImageFont.truetype(EMO, 109); e = Image.new("RGBA", (150, 150), (0, 0, 0, 0)); ImageDraw.Draw(e).text((75, 75), ch, font=f, embedded_color=True, anchor="mm")
        e = e.crop(e.getbbox()); k = size * s / max(e.size); e = e.resize((max(1, int(e.width * k)), max(1, int(e.height * k))), Image.LANCZOS)
        im.alpha_composite(e, (int(c[0] - e.width / 2), int(c[1] - e.height / 2)))
    return draw
def words(lines, size, color=(40, 34, 30)):
    def draw(im, d, c, s):
        f = ImageFont.truetype(FXB, size * s); lh = size * 1.12 * s; y = c[1] - lh * (len(lines) - 1) / 2
        for ln in lines:
            if isinstance(ln, tuple):                         # (글자, 색)
                d.text((c[0], y), ln[0], font=f, fill=ln[1], anchor="mm")
            else: d.text((c[0], y), ln, font=f, fill=color, anchor="mm")
            y += lh
    return draw


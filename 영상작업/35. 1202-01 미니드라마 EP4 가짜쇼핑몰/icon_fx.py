# -*- coding: utf-8 -*-
# 아이콘 연출 (1202-01 미니 드라마 EP.4 가짜 쇼핑몰) — 이전 편 연출 재사용 없음
#  seller   : 흐림 없음. 고급스러운 가게 배지 "LUXE SCARF"가 뒤집히며 뒷면 "UNKNOWN SELLER ?"가 드러남 → "WHO IS THE SELLER?"
#  toocheap : 배경 중간 흐림. 가격표 "$240"에 빨간 줄 → "$9"가 통통 튀며 등장, 위에서 경광등이 빙글 → "TOO GOOD TO BE TRUE"
#  shield   : 배경 약하게 흐림. 신용카드가 미끄러져 들어오고 초록 방패가 감싸며, 되돌아오는 화살표(이의 제기) → "PAY BY CREDIT CARD"
#  ※ 가게 이름·가격은 지어낸 것
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from drama_fx_common import *
HERE = os.path.dirname(os.path.abspath(__file__))

T_FLIP, T_P1 = 0.6, 1.3
def _badge(w, t):
    W_ = w * SS; Hh = int(W_ * 0.42); k = ease((t - T_FLIP) / 0.4); sx = abs(math.cos(math.pi * k)); back = k > 0.5
    im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fill = (30, 32, 40) if not back else (250, 250, 252); edge = (212, 175, 90) if not back else RED
    d.rounded_rectangle((0, 0, W_ - 1, Hh - 1), radius=int(Hh * 0.18), fill=fill + (255,), outline=edge + (255,), width=SS * 6)
    if not back:
        ctext(d, W_ / 2, Hh * 0.42, "LUXE SCARF", F(Hh * 0.26), (230, 200, 120, 255)); ctext(d, W_ / 2, Hh * 0.74, "OFFICIAL STORE", F(Hh * 0.11, FONT_B), (200, 190, 160, 255))
    else:
        ctext(d, W_ / 2, Hh * 0.38, "UNKNOWN SELLER", F(Hh * 0.18), RED + (255,)); ctext(d, W_ / 2, Hh * 0.72, "?", F(Hh * 0.3), INK + (255,))
    im = im.resize((max(2, int(W_ * max(0.04, sx))), Hh), Image.LANCZOS); c = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); c.alpha_composite(im, ((W_ - im.width) // 2, 0))
    return c.resize((w, Hh // SS), Image.LANCZOS)

T_STRIKE, T_NEW, T_SIREN, T_P2 = 0.4, 0.7, 1.0, 1.45
def _price(w, t):
    W_ = w * SS; Hh = int(W_ * 0.6); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # 경광등
    if t >= T_SIREN:
        cx, cy, r = W_ / 2, Hh * 0.14, Hh * 0.11; a = (t - T_SIREN) * 9
        for j in range(2):
            ang = a + j * math.pi; d.pieslice((cx - r * 3, cy - r * 3, cx + r * 3, cy + r * 3), math.degrees(ang) - 18, math.degrees(ang) + 18, fill=(255, 80, 60, 90))
        d.rounded_rectangle((cx - r, cy - r, cx + r, cy + r * 0.9), radius=int(r * 0.6), fill=RED + (255,), outline=INK + (255,), width=SS * 4)
    # 가격표
    tx, ty, tw, th = W_ * 0.12, Hh * 0.34, W_ * 0.76, Hh * 0.5
    d.polygon([(tx, ty + th / 2), (tx + th * 0.35, ty), (tx + tw, ty), (tx + tw, ty + th), (tx + th * 0.35, ty + th)], fill=(255, 248, 225, 255), outline=INK + (255,))
    d.ellipse((tx + th * 0.2, ty + th / 2 - th * 0.07, tx + th * 0.34, ty + th / 2 + th * 0.07), fill=INK + (255,))
    f = F(th * 0.36); d.text((tx + th * 0.55, ty + th * 0.08), "$240", font=f, fill=GREY + (255,))
    k = ease((t - T_STRIKE) / 0.2)
    if k > 0: d.line([(tx + th * 0.5, ty + th * 0.3), (tx + th * 0.5 + f.getlength("$240") * k + 10, ty + th * 0.3)], fill=RED + (255,), width=SS * 8)
    if t >= T_NEW:
        u = pop_((t - T_NEW) / 0.35); fb = F(th * 0.5 * (0.5 + 0.5 * u)); ctext(d, tx + tw * 0.68, ty + th * 0.66, "$9", fb, RED + (255,))
    return im.resize((w, Hh // SS), Image.LANCZOS)

T_SLIDE, T_SHIELD, T_LOOP, T_P3 = 0.25, 0.7, 1.05, 1.5
def _shield(w, t):
    W_ = w * SS; Hh = int(W_ * 0.6); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = W_ / 2, Hh * 0.5
    if t >= T_SHIELD:                                         # 방패
        k = pop_((t - T_SHIELD) / 0.35); r = Hh * 0.46 * k
        pts = [(cx - r, cy - r * 0.8), (cx, cy - r * 1.05), (cx + r, cy - r * 0.8), (cx + r * 0.85, cy + r * 0.3), (cx, cy + r * 1.05), (cx - r * 0.85, cy + r * 0.3)]
        d.polygon(pts, fill=(46, 170, 90, 200), outline=(20, 90, 50, 255))
    u = ease((t - T_SLIDE) / 0.4); cw, ch = W_ * 0.42, W_ * 0.27; x = -cw + (cx - cw / 2 + cw) * u; y = cy - ch / 2
    d.rounded_rectangle((x, y, x + cw, y + ch), radius=int(ch * 0.12), fill=BLUE + (255,), outline=INK + (255,), width=SS * 3)
    d.rounded_rectangle((x + cw * 0.1, y + ch * 0.32, x + cw * 0.28, y + ch * 0.55), radius=int(ch * 0.05), fill=(230, 190, 80, 255))
    for j in range(4): d.rounded_rectangle((x + cw * (0.1 + 0.2 * j), y + ch * 0.72, x + cw * (0.25 + 0.2 * j), y + ch * 0.8), radius=4, fill=(220, 230, 255, 255))
    if t >= T_LOOP:                                           # 되돌아오는 화살표(이의 제기)
        k = ease((t - T_LOOP) / 0.35); r = W_ * 0.3; a1 = 200 + 300 * k
        d.arc((cx - r, cy - r, cx + r, cy + r), 200, a1, fill=(255, 255, 255, 255), width=SS * 8)
        ang = math.radians(a1); ax, ay = cx + r * math.cos(ang), cy + r * math.sin(ang)
        d.ellipse((ax - SS * 10, ay - SS * 10, ax + SS * 10, ay + SS * 10), fill=(255, 255, 255, 255))
    return im.resize((w, Hh // SS), Image.LANCZOS)

def popup(fr, kind, t):
    if t < 0 or t >= DUR: return fr
    mode = fr.mode; W, H = fr.size; o = fade_out(t)
    if kind == "seller":
        out = fr.convert("RGBA"); card = _badge(int(W * 0.8), t); u = pop_(t / 0.4)
        x = (W - card.width) / 2; y = 480 - (1 - u) * 80
        shadow(out, int(x), int(y), card.width, card.height, a=110); paste(out, alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
        if t >= T_P1: pill_at(out, "WHO IS THE SELLER?", 60, RED, W / 2, y + card.height + 80, t - T_P1, 1 - o)
        return out.convert(mode)
    if kind == "toocheap":
        out = blur(fr, 12 * ease(t / 0.22) * (1 - o)); card = _price(int(W * 0.84), t); u = pop_(t / 0.4)
        x = (W - card.width) / 2; y = 400 + (1 - u) * 80
        paste(out, alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
        if t >= T_P2: pill_at(out, "TOO GOOD TO BE TRUE", 60, RED, W / 2, y + card.height + 40, t - T_P2, 1 - o)
        return out.convert(mode)
    out = blur(fr, 8 * ease(t / 0.22) * (1 - o)); card = _shield(int(W * 0.84), t)
    x = (W - card.width) / 2; y = 420
    paste(out, alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
    if t >= T_P3: pill_at(out, "PAY BY CREDIT CARD", 60, GREEN, W / 2, y + card.height + 50, t - T_P3, 1 - o)
    return out.convert(mode)

def sfx(sr, kind="seller"):
    s = Snd(sr)
    if kind == "seller":
        s.add(0.0, s.gl(600, 700, 0.15, 0.07)); s.add(T_FLIP, s.gl(300, 900, 0.35, 0.08)); s.add(T_P1, s.gl(330, 320, 0.3, 0.1))
    elif kind == "toocheap":
        s.add(T_STRIKE, s.gl(320, 200, 0.18, 0.1)); s.add(T_NEW, s.gl(500, 1000, 0.15, 0.1))
        for j in range(3): s.add(T_SIREN + j * 0.25, s.gl(700, 950, 0.22, 0.06))       # 경광등 '위잉'
        s.add(T_P2, s.gl(330, 320, 0.3, 0.1))
    else:
        s.add(T_SLIDE, s.gl(400, 600, 0.35, 0.07)); s.add(T_SHIELD, s.gl(660, 670, 0.3, 0.09)); s.add(T_LOOP, s.gl(500, 800, 0.35, 0.07))
        s.add(T_P3, s.gl(1046, 1060, 0.3, 0.09)); s.add(T_P3 + 0.1, s.gl(1318, 1330, 0.35, 0.06))
    return s.x

KINDS = ("seller", "toocheap", "shield")
if __name__ == "__main__":
    sheet(popup, KINDS, HERE); print("ok", [round(float(abs(sfx(24000, k)).max()), 3) for k in KINDS])

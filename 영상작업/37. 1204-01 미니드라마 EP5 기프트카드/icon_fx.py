# -*- coding: utf-8 -*-
# 아이콘 연출 (1204-01 미니 드라마 EP.5 기프트카드) — 이전 편 연출 재사용 없음
#  giftflip : 배경 중간 흐림. 리본 달린 기프트카드 "GIFT"가 빙글 돌아 뒷면 "PAYMENT"가 나오면 빨간 금지 표시 → "GIFTS, NOT PAYMENTS"
#  hangup   : 흐림 없음. 통화 화면(타이머 째깍) + 말풍선 "Stay on the line!" → 빨간 종료 버튼이 눌리며 화면이 어두워짐 → "HANG UP"
#  report   : 배경 약하게 흐림. 기프트카드와 영수증이 클립으로 묶이고, 전화 아이콘에서 초록 신호 3줄 → "CALL THE CARD COMPANY"
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from drama_fx_common import *
HERE = os.path.dirname(os.path.abspath(__file__))

T_SPIN0, T_SPIN1, T_BAN, T_P1 = 0.35, 0.85, 0.95, 1.4
def _gift(w, t):
    W_ = w * SS; Hh = int(W_ * 0.62); k = ease((t - T_SPIN0) / (T_SPIN1 - T_SPIN0)); sx = abs(math.cos(math.pi * k)); back = k > 0.5
    cw, ch = W_ * 0.7, W_ * 0.44; card = Image.new("RGBA", (int(cw), int(ch)), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    if not back:
        d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=int(ch * 0.1), fill=(120, 90, 220, 255), outline=INK + (255,), width=SS * 3)
        d.rectangle((cw * 0.62, 0, cw * 0.7, ch), fill=(240, 60, 70, 255)); d.rectangle((0, ch * 0.42, cw, ch * 0.52), fill=(240, 60, 70, 255))
        ctext(d, cw * 0.3, ch * 0.75, "GIFT", F(ch * 0.2), (255, 255, 255, 255))
    else:
        d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=int(ch * 0.1), fill=(235, 235, 240, 255), outline=INK + (255,), width=SS * 3)
        d.rectangle((0, ch * 0.12, cw, ch * 0.3), fill=(60, 60, 70, 255)); ctext(d, cw / 2, ch * 0.62, "PAYMENT", F(ch * 0.2), INK + (255,))
    card = card.resize((max(2, int(cw * max(0.04, sx))), int(ch)), Image.LANCZOS)
    im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); im.alpha_composite(card, (int((W_ - card.width) / 2), int((Hh - ch) / 2)))
    if t >= T_BAN:
        d2 = ImageDraw.Draw(im); u = pop_((t - T_BAN) / 0.35); r = Hh * 0.45 * u; cx, cy = W_ / 2, Hh / 2
        d2.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RED + (235,), width=SS * 14)
        d2.line([(cx - r * 0.7, cy + r * 0.7), (cx + r * 0.7, cy - r * 0.7)], fill=RED + (235,), width=SS * 14)
    return im.resize((w, Hh // SS), Image.LANCZOS)

T_BUB, T_PRESS, T_P2 = 0.35, 0.95, 1.35
def _call(w, t):
    W_ = w * SS; Hh = int(W_ * 1.0); im, d = card_bg(W_, Hh, dark=True)
    dim = ease((t - T_PRESS) / 0.25)
    secs = int(1500 + t * 30); ctext(d, W_ / 2, Hh * 0.16, f"{secs // 60:02d}:{secs % 60:02d}", F(Hh * 0.09, FONT_B), lerp((240, 244, 248), (90, 96, 106), dim) + (255,))
    r = Hh * 0.12; d.ellipse((W_ / 2 - r, Hh * 0.34 - r, W_ / 2 + r, Hh * 0.34 + r), fill=lerp((150, 156, 166), (70, 74, 82), dim) + (255,))
    if T_BUB <= t < T_PRESS + 0.2:
        u = pop_((t - T_BUB) / 0.3); bw, bh = W_ * 0.8 * u, Hh * 0.13 * u; bx, by = (W_ - bw) / 2, Hh * 0.5
        d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=int(bh * 0.4) + 1, fill=(250, 250, 252, 255))
        if u > 0.8: ctext(d, W_ / 2, by + bh / 2, "Stay on the line!", F(Hh * 0.055, FONT_B), RED + (255,))
    pr = 1 - 0.15 * (1 - abs(1 - 2 * min(1.0, max(0.0, (t - T_PRESS) / 0.2)))) if t >= T_PRESS else 1
    r2 = Hh * 0.09 * pr; cx, cy = W_ / 2, Hh * 0.82
    d.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=RED + (255,))
    d.rounded_rectangle((cx - r2 * 0.55, cy - r2 * 0.15, cx + r2 * 0.55, cy + r2 * 0.18), radius=int(r2 * 0.12), fill=(255, 255, 255, 255))
    return im.resize((w, Hh // SS), Image.LANCZOS)

T_CLIP, T_RING, T_P3 = 0.5, 0.9, 1.45
def _report(w, t):
    W_ = w * SS; Hh = int(W_ * 0.6); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = ease(t / 0.4); k = ease((t - T_CLIP) / 0.3)
    gx = W_ * 0.05 + (W_ * 0.1) * k; gy = Hh * 0.2
    d.rounded_rectangle((gx, gy, gx + W_ * 0.36, gy + W_ * 0.23), radius=int(W_ * 0.02), fill=(120, 90, 220, int(255 * u)), outline=INK + (int(255 * u),), width=SS * 3)
    rx = W_ * 0.34 - (W_ * 0.08) * k; ry = Hh * 0.12
    d.rectangle((rx, ry, rx + W_ * 0.2, ry + Hh * 0.6), fill=(255, 255, 255, int(255 * u)), outline=GREY + (int(255 * u),), width=SS * 2)
    for j in range(5): d.line([(rx + W_ * 0.03, ry + Hh * (0.1 + 0.09 * j)), (rx + W_ * 0.17, ry + Hh * (0.1 + 0.09 * j))], fill=(190, 194, 200, int(255 * u)), width=SS * 3)
    if k > 0: d.rounded_rectangle((W_ * 0.3, Hh * 0.06, W_ * 0.34, Hh * 0.3), radius=SS * 6, outline=(120, 124, 132, 255), width=SS * 5)   # 클립
    if t >= T_RING:                                           # 전화 + 신호
        cx, cy, r = W_ * 0.78, Hh * 0.45, Hh * 0.2; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN + (255,))
        d.arc((cx - r * 0.5, cy - r * 0.5, cx + r * 0.5, cy + r * 0.5), 100, 260, fill=(255, 255, 255, 255), width=SS * 8)
        for j in range(3):
            a = ease((t - T_RING - j * 0.12) / 0.2)
            if a > 0: rr = r * (1.3 + 0.35 * j); d.arc((cx - rr, cy - rr, cx + rr, cy + rr), -50, 50, fill=GREEN + (int(255 * a),), width=SS * 6)
    return im.resize((w, Hh // SS), Image.LANCZOS)

def popup(fr, kind, t):
    if t < 0 or t >= DUR: return fr
    mode = fr.mode; W, H = fr.size; o = fade_out(t)
    if kind == "giftflip":
        out = blur(fr, 12 * ease(t / 0.22) * (1 - o)); card = _gift(int(W * 0.84), t); u = pop_(t / 0.4)
        x = (W - card.width) / 2; y = 430 - (1 - u) * 60
        paste(out, alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
        if t >= T_P1: pill_at(out, "GIFTS, NOT PAYMENTS", 60, RED, W / 2, y + card.height + 50, t - T_P1, 1 - o)
        return out.convert(mode)
    if kind == "hangup":
        out = fr.convert("RGBA"); card = _call(int(W * 0.5), t); u = pop_(t / 0.4)
        x = (W - card.width) / 2 + (1 - u) * 400 + o * 400; y = 380
        shadow(out, int(x), int(y), card.width, card.height, a=120); paste(out, card, x, y)
        if t >= T_P2: pill_at(out, "HANG UP", 70, RED, W / 2, y + card.height + 70, t - T_P2, 1 - o)
        return out.convert(mode)
    out = blur(fr, 8 * ease(t / 0.22) * (1 - o)); card = _report(int(W * 0.86), t)
    x = (W - card.width) / 2; y = 460
    paste(out, alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
    if t >= T_P3: pill_at(out, "CALL THE CARD COMPANY", 56, GREEN, W / 2, y + card.height + 60, t - T_P3, 1 - o)
    return out.convert(mode)

def sfx(sr, kind="giftflip"):
    s = Snd(sr)
    if kind == "giftflip":
        s.add(T_SPIN0, s.gl(400, 900, 0.45, 0.07)); s.add(T_BAN, s.gl(260, 200, 0.3, 0.12)); s.add(T_P1, s.gl(330, 320, 0.3, 0.1))
    elif kind == "hangup":
        for j in range(4): s.add(0.1 + j * 0.25, s.tick(0.05))                         # 째깍
        s.add(T_BUB, s.gl(700, 900, 0.15, 0.07)); s.add(T_PRESS, s.gl(480, 240, 0.35, 0.12)); s.add(T_P2, s.gl(330, 320, 0.3, 0.1))
    else:
        s.add(T_CLIP, s.gl(1200, 900, 0.08, 0.07)); s.add(T_RING, s.gl(440, 445, 0.3, 0.07)); s.add(T_RING + 0.4, s.gl(440, 445, 0.3, 0.06))
        s.add(T_P3, s.gl(1046, 1060, 0.3, 0.09)); s.add(T_P3 + 0.1, s.gl(1318, 1330, 0.35, 0.06))
    return s.x

KINDS = ("giftflip", "hangup", "report")
if __name__ == "__main__":
    sheet(popup, KINDS, HERE); print("ok", [round(float(abs(sfx(24000, k)).max()), 3) for k in KINDS])

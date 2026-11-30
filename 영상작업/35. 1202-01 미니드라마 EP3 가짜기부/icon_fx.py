# -*- coding: utf-8 -*-
# 아이콘 연출 (1202-01 미니 드라마 EP.3 가짜 기부) — 이전 편 연출 재사용 없음
#  search    : 흐림 없음. 검색창에 "Happy Paws Rescue + scam"이 한 글자씩 → 결과 줄 3개가 내려오며 빨간 경고 표시 → "CHECK FIRST"
#  lookalike : 배경 중간 흐림. 이름표 2장 "HAPPY PAWS RESCUE" / "HAPPY PAW RESCUE" — 돋보기가 지나가며 빠진 글자 자리에 빨간 동그라미 → "SPOT THE FAKE"
#  payment   : 배경 약하게 흐림. 결제 방법 5줄이 차례로 — 신용카드·수표는 초록 체크, 기프트카드·송금·코인은 빨간 X → "CARD OR CHECK"
#  ※ 단체 이름은 지어낸 것(실제 단체 아님)
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from drama_fx_common import *
HERE = os.path.dirname(os.path.abspath(__file__))

QUERY = "Happy Paws Rescue + scam"; T_TYPE0, T_TYPE1, T_ROWS, T_P1 = 0.2, 0.9, (1.0, 1.15, 1.3), 1.5
def _search(w, t):
    W_ = w * SS; Hh = int(W_ * 0.62); im, d = card_bg(W_, Hh)
    by = Hh * 0.08; bh = Hh * 0.2
    d.rounded_rectangle((W_ * 0.05, by, W_ * 0.95, by + bh), radius=int(bh / 2), fill=(240, 242, 246, 255), outline=(180, 186, 196, 255), width=SS * 2)
    r = bh * 0.22; cx, cy = W_ * 0.05 + bh * 0.55, by + bh * 0.45
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GREY + (255,), width=SS * 3); d.line([(cx + r * 0.7, cy + r * 0.7), (cx + r * 1.4, cy + r * 1.4)], fill=GREY + (255,), width=SS * 3)
    n = int(len(QUERY) * ease((t - T_TYPE0) / (T_TYPE1 - T_TYPE0))) if t >= T_TYPE0 else 0
    f = F(bh * 0.42, FONT_B); d.text((W_ * 0.05 + bh * 1.05, by + bh * 0.24), QUERY[:n] + ("|" if int(t * 4) % 2 == 0 and n < len(QUERY) else ""), font=f, fill=INK + (255,))
    for i, tr in enumerate(T_ROWS):
        k = ease((t - tr) / 0.2)
        if k <= 0: continue
        y = Hh * 0.38 + i * Hh * 0.2 - (1 - k) * 20
        d.rounded_rectangle((W_ * 0.05, y, W_ * 0.95, y + Hh * 0.15), radius=int(Hh * 0.03), fill=(255, 236, 234, int(255 * k)))
        xmark(d, W_ * 0.1, y + Hh * 0.075, Hh * 0.045, RED)
        d.rounded_rectangle((W_ * 0.17, y + Hh * 0.045, W_ * (0.75 - 0.1 * i), y + Hh * 0.105), radius=int(Hh * 0.02), fill=(200, 120, 120, int(255 * k)))
    return im.resize((w, Hh // SS), Image.LANCZOS)

REAL, FAKE = "HAPPY PAWS RESCUE", "HAPPY PAW RESCUE"; T_MAG0, T_MAG1, T_RING, T_P2 = 0.4, 1.1, 1.15, 1.5
def _names(w, t):
    W_ = w * SS; Hh = int(W_ * 0.5); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = F(Hh * 0.13)
    for i, (txt, col) in enumerate(((REAL, GREEN), (FAKE, RED))):
        y = Hh * (0.05 + i * 0.5); d.rounded_rectangle((0, y, W_ - 1, y + Hh * 0.4), radius=int(Hh * 0.08), fill=(250, 250, 252, 250), outline=(lerp(GREY, col, ease((t - T_RING) / 0.2)) if t >= T_RING else GREY) + (255,), width=SS * 4)
        d.ellipse((W_ * 0.04, y + Hh * 0.1, W_ * 0.04 + Hh * 0.2, y + Hh * 0.3), fill=(232, 80, 90, 255))
        d.text((W_ * 0.04 + Hh * 0.28, y + Hh * 0.12), txt, font=f, fill=INK + (255,))
        if i == 1 and t >= T_RING:                         # 빠진 S 자리
            x = W_ * 0.04 + Hh * 0.28 + f.getlength("HAPPY PAW"); k = pop_((t - T_RING) / 0.3); rr = Hh * 0.11 * k
            d.ellipse((x - rr, y + Hh * 0.2 - rr, x + rr, y + Hh * 0.2 + rr), outline=RED + (255,), width=SS * 5)
    if T_MAG0 <= t < T_RING + 0.6:                         # 돋보기가 지나감
        u = ease((t - T_MAG0) / (T_MAG1 - T_MAG0)); mx = W_ * (0.15 + 0.5 * u); my = Hh * 0.55; r = Hh * 0.16
        d.ellipse((mx - r, my - r, mx + r, my + r), outline=INK + (255,), width=SS * 6); d.line([(mx + r * 0.7, my + r * 0.7), (mx + r * 1.5, my + r * 1.5)], fill=INK + (255,), width=SS * 9)
    return im.resize((w, Hh // SS), Image.LANCZOS)

PAYS = [("Credit card", True), ("Check", True), ("Gift card", False), ("Wire transfer", False), ("Crypto", False)]; T_PAY0, T_P3 = 0.3, 1.55
def _pays(w, t):
    W_ = w * SS; rh = int(W_ * 0.1); Hh = rh * 5 + int(rh * 0.6); im, d = card_bg(W_, Hh, dark=True)
    f = F(rh * 0.42, FONT_B)
    for i, (txt, ok) in enumerate(PAYS):
        k = ease((t - (T_PAY0 + i * 0.2)) / 0.18)
        if k <= 0: continue
        y = rh * 0.3 + i * rh; col = (240, 244, 248) if ok else (150, 156, 166)
        d.text((W_ * 0.08, y + rh * 0.22), txt, font=f, fill=col + (int(255 * k),))
        (check if ok else xmark)(d, W_ * 0.88, y + rh * 0.5, rh * 0.3 * min(1.0, pop_((t - (T_PAY0 + i * 0.2)) / 0.3) * 1.1), GREEN if ok else RED)
        if not ok: d.line([(W_ * 0.07, y + rh * 0.52), (W_ * 0.07 + f.getlength(txt) * k + 10, y + rh * 0.52)], fill=RED + (200,), width=SS * 4)
    return im.resize((w, Hh // SS), Image.LANCZOS)

def popup(fr, kind, t):
    if t < 0 or t >= DUR: return fr
    mode = fr.mode; W, H = fr.size; o = fade_out(t)
    if kind == "search":
        out = fr.convert("RGBA"); card = _search(int(W * 0.88), t); u = pop_(t / 0.4)
        x = (W - card.width) / 2; y = 420 - (1 - u) * 300 - o * 200
        shadow(out, int(x), int(y), card.width, card.height, a=100); paste(out, alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
        if t >= T_P1: pill_at(out, "CHECK FIRST", 64, RED, W / 2, y + card.height + 70, t - T_P1, 1 - o)
        return out.convert(mode)
    if kind == "lookalike":
        out = blur(fr, 12 * ease(t / 0.22) * (1 - o)); card = _names(int(W * 0.86), t); u = pop_(t / 0.4)
        x = (W - card.width) / 2 + (1 - u) * 200; y = 470
        paste(out, alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
        if t >= T_P2: pill_at(out, "SPOT THE FAKE", 64, RED, W / 2, y + card.height + 70, t - T_P2, 1 - o)
        return out.convert(mode)
    out = blur(fr, 8 * ease(t / 0.22) * (1 - o)); card = _pays(int(W * 0.8), t); u = pop_(t / 0.4)
    x = (W - card.width) / 2; y = 420 + (1 - u) * 100
    shadow(out, int(x), int(y), card.width, card.height, a=110); paste(out, alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
    if t >= T_P3: pill_at(out, "CARD OR CHECK", 64, GREEN, W / 2, y + card.height + 70, t - T_P3, 1 - o)
    return out.convert(mode)

def sfx(sr, kind="search"):
    s = Snd(sr)
    if kind == "search":
        for i in range(10): s.add(T_TYPE0 + i * (T_TYPE1 - T_TYPE0) / 10, s.tick(0.06))
        for tr in T_ROWS: s.add(tr, s.gl(420, 380, 0.12, 0.08))
        s.add(T_P1, s.gl(330, 320, 0.3, 0.1))
    elif kind == "lookalike":
        s.add(T_MAG0, s.gl(500, 700, 0.6, 0.05)); s.add(T_RING, s.gl(988, 990, 0.2, 0.1)); s.add(T_RING + 0.12, s.gl(740, 745, 0.3, 0.09))
        s.add(T_P2, s.gl(330, 320, 0.3, 0.1))
    else:
        for i, (_, ok) in enumerate(PAYS): s.add(T_PAY0 + i * 0.2, s.gl(880, 890, 0.15, 0.08) if ok else s.gl(260, 240, 0.18, 0.09))
        s.add(T_P3, s.gl(1046, 1060, 0.3, 0.09)); s.add(T_P3 + 0.1, s.gl(1318, 1330, 0.35, 0.06))
    return s.x

KINDS = ("search", "lookalike", "payment")
if __name__ == "__main__":
    sheet(popup, KINDS, HERE); print("ok", [round(float(abs(sfx(24000, k)).max()), 3) for k in KINDS])

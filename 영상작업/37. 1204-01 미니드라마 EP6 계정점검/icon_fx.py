# -*- coding: utf-8 -*-
# 아이콘 연출 (1204-01 미니 드라마 EP.6 시즌 끝 계정 점검) — 이전 편 연출 재사용 없음
#  keyswap  : 배경 중간 흐림. 낡은 회색 열쇠가 금이 가며 부서져 흩어지고, 그 자리에 반짝이는 새 열쇠가 빛나며 생김 → "NEW PASSWORDS"
#  mappins  : 흐림 없음. 작은 지구 지도 카드에 모르는 위치 핀 3개가 빨갛게 꽂혔다가, 하나씩 '쏙' 빠지며 사라짐 → "SIGN OUT EVERYWHERE"
#  toggles  : 배경 약하게 흐림. 설정 목록 3줄(복구 이메일 ✓, 복구 전화 ✓, 자동 전달) — 마지막 스위치가 켜짐→꺼짐으로 딸깍 → "CHECK YOUR SETTINGS"
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from drama_fx_common import *
HERE = os.path.dirname(os.path.abspath(__file__))

T_CRACK, T_BREAK, T_NEW, T_P1 = 0.35, 0.7, 1.0, 1.45
def _key(d, cx, cy, L, col, a=255):
    r = L * 0.18; d.ellipse((cx - L / 2 - r, cy - r, cx - L / 2 + r, cy + r), fill=col + (a,), outline=INK + (a,), width=SS * 3)
    d.ellipse((cx - L / 2 - r * 0.4, cy - r * 0.4, cx - L / 2 + r * 0.4, cy + r * 0.4), fill=(0, 0, 0, 0))
    d.rectangle((cx - L / 2 + r, cy - L * 0.04, cx + L / 2, cy + L * 0.04), fill=col + (a,), outline=INK + (a,))
    for x0 in (0.28, 0.4): d.rectangle((cx + L * x0, cy, cx + L * (x0 + 0.06), cy + L * 0.12), fill=col + (a,), outline=INK + (a,))
def _keys(w, t):
    W_ = w * SS; Hh = int(W_ * 0.5); im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy, L = W_ / 2, Hh / 2, W_ * 0.6
    if t < T_BREAK:
        sh = 6 * math.sin(t * 80) * ease((t - T_CRACK) / 0.2) if t >= T_CRACK else 0
        _key(d, cx + sh, cy, L, (150, 154, 160))
        if t >= T_CRACK: d.line([(cx - L * 0.1, cy - L * 0.1), (cx, cy + L * 0.02), (cx + L * 0.08, cy - L * 0.06)], fill=INK + (255,), width=SS * 4)
    elif t < T_NEW + 0.3:
        u = ease((t - T_BREAK) / 0.45); rng = np.random.default_rng(3)
        for j in range(26):
            ang = rng.uniform(0, 2 * math.pi); dist = rng.uniform(0.2, 1.0) * W_ * 0.45 * u; s = rng.uniform(4, 10) * SS
            x = cx + rng.uniform(-L / 2, L / 2) + dist * math.cos(ang); y = cy + dist * math.sin(ang) + u * u * Hh * 0.3
            d.rectangle((x, y, x + s, y + s), fill=(150, 154, 160, int(255 * (1 - u))))
    if t >= T_NEW:
        k = pop_((t - T_NEW) / 0.35); _key(d, cx, cy, L * (0.5 + 0.5 * k), (245, 200, 60))
        for j in range(6):
            a = j * math.pi / 3 + t * 2; rr = W_ * 0.36 * k; x, y = cx + rr * math.cos(a), cy + rr * 0.5 * math.sin(a)
            d.ellipse((x - SS * 6, y - SS * 6, x + SS * 6, y + SS * 6), fill=(255, 240, 160, 220))
    return im.resize((w, Hh // SS), Image.LANCZOS)

PINS = [(0.22, 0.38), (0.55, 0.3), (0.78, 0.55)]; T_PIN, T_OUT, T_P2 = (0.25, 0.4, 0.55), (0.85, 1.0, 1.15), 1.45
def _map(w, t):
    W_ = w * SS; Hh = int(W_ * 0.55); im, d = card_bg(W_, Hh)
    for (x, y, rw, rh) in ((0.08, 0.25, 0.25, 0.4), (0.38, 0.2, 0.18, 0.35), (0.42, 0.58, 0.12, 0.3), (0.6, 0.22, 0.3, 0.3), (0.75, 0.6, 0.15, 0.22)):
        d.rounded_rectangle((W_ * x, Hh * y, W_ * (x + rw), Hh * (y + rh)), radius=int(Hh * 0.08), fill=(206, 226, 214, 255))
    for i, (px, py) in enumerate(PINS):
        kin = pop_((t - T_PIN[i]) / 0.3) if t >= T_PIN[i] else 0; kout = ease((t - T_OUT[i]) / 0.2)
        if kin <= 0 or kout >= 1: continue
        x, y = W_ * px, Hh * py - kout * Hh * 0.2; r = Hh * 0.07 * kin; a = int(255 * (1 - kout))
        d.ellipse((x - r, y - r * 2.2, x + r, y - r * 0.2), fill=RED + (a,)); d.polygon([(x - r * 0.6, y - r * 0.8), (x + r * 0.6, y - r * 0.8), (x, y)], fill=RED + (a,))
        d.ellipse((x - r * 0.35, y - r * 1.55, x + r * 0.35, y - r * 0.85), fill=(255, 255, 255, a))
    return im.resize((w, Hh // SS), Image.LANCZOS)

ROWS = ["Recovery email", "Recovery phone", "Auto-forward"]; T_ROW, T_FLIPOFF, T_P3 = (0.25, 0.4, 0.55), 1.0, 1.45
def _toggles(w, t):
    W_ = w * SS; rh = int(W_ * 0.14); Hh = rh * 3 + int(rh * 0.5); im, d = card_bg(W_, Hh)
    f = F(rh * 0.36, FONT_B)
    for i, txt in enumerate(ROWS):
        k = ease((t - T_ROW[i]) / 0.18)
        if k <= 0: continue
        y = rh * 0.25 + i * rh; d.text((W_ * 0.07, y + rh * 0.28), txt, font=f, fill=INK + (int(255 * k),))
        if i < 2: check(d, W_ * 0.62, y + rh * 0.5, rh * 0.18, GREEN)
        on = True if i < 2 else t < T_FLIPOFF
        sw_x, sw_y = W_ * 0.74, y + rh * 0.28; sw_w, sw_h = W_ * 0.18, rh * 0.44
        col = (GREEN if on else (190, 194, 200)) if i < 2 else (RED if on else (190, 194, 200))
        d.rounded_rectangle((sw_x, sw_y, sw_x + sw_w, sw_y + sw_h), radius=int(sw_h / 2), fill=col + (int(255 * k),))
        pos = 1.0 if on else 0.0
        if i == 2 and t >= T_FLIPOFF: pos = 1 - ease((t - T_FLIPOFF) / 0.15)
        kx = sw_x + sw_h * 0.5 + (sw_w - sw_h) * pos; d.ellipse((kx - sw_h * 0.42, sw_y + sw_h * 0.08, kx + sw_h * 0.42, sw_y + sw_h * 0.92), fill=(255, 255, 255, 255))
    return im.resize((w, Hh // SS), Image.LANCZOS)

def popup(fr, kind, t):
    if t < 0 or t >= DUR: return fr
    mode = fr.mode; W, H = fr.size; o = fade_out(t)
    if kind == "keyswap":
        out = blur(fr, 12 * ease(t / 0.22) * (1 - o)); card = _keys(int(W * 0.86), t)
        x = (W - card.width) / 2; y = 460
        paste(out, alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
        if t >= T_P1: pill_at(out, "NEW PASSWORDS", 64, GREEN, W / 2, y + card.height + 60, t - T_P1, 1 - o)
        return out.convert(mode)
    if kind == "mappins":
        out = fr.convert("RGBA"); card = _map(int(W * 0.86), t); u = pop_(t / 0.4)
        x = (W - card.width) / 2; y = 440 - (1 - u) * 80
        shadow(out, int(x), int(y), card.width, card.height, a=110); paste(out, alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
        if t >= T_P2: pill_at(out, "SIGN OUT EVERYWHERE", 58, RED, W / 2, y + card.height + 70, t - T_P2, 1 - o)
        return out.convert(mode)
    out = blur(fr, 8 * ease(t / 0.22) * (1 - o)); card = _toggles(int(W * 0.84), t); u = pop_(t / 0.4)
    x = (W - card.width) / 2; y = 460 + (1 - u) * 80
    shadow(out, int(x), int(y), card.width, card.height, a=100); paste(out, alpha(card, min(1.0, t / 0.1) * (1 - o)), x, y)
    if t >= T_P3: pill_at(out, "CHECK YOUR SETTINGS", 58, GREEN, W / 2, y + card.height + 70, t - T_P3, 1 - o)
    return out.convert(mode)

def sfx(sr, kind="keyswap"):
    s = Snd(sr)
    if kind == "keyswap":
        s.add(T_CRACK, s.gl(300, 260, 0.2, 0.08)); s.add(T_BREAK, s.gl(500, 200, 0.4, 0.08))
        s.add(T_NEW, s.gl(1046, 1060, 0.3, 0.08)); s.add(T_NEW + 0.12, s.gl(1568, 1580, 0.35, 0.06)); s.add(T_P1, s.gl(1318, 1330, 0.3, 0.07))
    elif kind == "mappins":
        for i in range(3): s.add(T_PIN[i], s.gl(600, 500, 0.1, 0.08)); s.add(T_OUT[i], s.gl(500, 900, 0.12, 0.08))
        s.add(T_P2, s.gl(330, 320, 0.3, 0.1))
    else:
        for i in range(3): s.add(T_ROW[i], s.gl(700, 720, 0.1, 0.06))
        s.add(T_FLIPOFF, s.tick(0.12)); s.add(T_FLIPOFF + 0.02, s.gl(900, 600, 0.1, 0.07))
        s.add(T_P3, s.gl(1046, 1060, 0.3, 0.09)); s.add(T_P3 + 0.1, s.gl(1318, 1330, 0.35, 0.06))
    return s.x

KINDS = ("keyswap", "mappins", "toggles")
if __name__ == "__main__":
    sheet(popup, KINDS, HERE); print("ok", [round(float(abs(sfx(24000, k)).max()), 3) for k in KINDS])

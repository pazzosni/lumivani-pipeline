# -*- coding: utf-8 -*-
"""make_hook_1205.py — EP.6 훅을 Seedance 없이 그림(1207-01_h1)으로 만드는 4초 클립 (2026-12-07, 0크레딧)
기준: 1207-01 뉴스편 훅(사용자 확인 "이런 식으로 확 와닿는 퀄리티면 된다")
  0.00~0.30  h1 빠른 확대 + 빨간 경보 깜빡임('띵'·경보음)
  0.30~0.95  화면 찢김·색 갈라짐·흔들림(지지직) — 0.50에 빨간 도장 "ONE LAST ATTACK?" 쾅
  0.95~1.15  루미 버튼에 청록 빛이 모임(휘익)
  1.15       버튼 '쾅' — 청록 충격파 고리가 화면 끝까지 퍼지고, 흰 번쩍임·큰 흔들림·반짝이, 도장이 날아감
  1.40~4.00  청록 빛이 남은 채 천천히 확대(말풍선 "Not this time!"은 build_drama가 얹음)
결과: Seedance_클립/hook_seedance_clean.mp4 (build_drama가 그대로 씀, 소리는 ep.py HOOK sounds)
"""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
sys.path.insert(0, UP)
from wm_clean import clean
W, H, FPS, DUR = 1080, 1920, 24, 4.0
BX, BY = 0.50, 0.575                     # 그림에서 버튼 위치(비율)
T_GL0, T_GL1, T_STAMP, T_CH0, T_SLAM = 0.30, 0.95, 0.50, 0.95, 1.15
TEAL, RED = (64, 225, 205), (232, 52, 52)
FONT = os.path.join(UP, "fonts", "Inter-ExtraBold.otf")
OUT = os.path.join(HERE, "Seedance_클립", "hook_seedance_clean.mp4")

def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
src = clean(Image.open(os.path.join(HERE, "1207-01_h1.jpg")).convert("RGB"))
s = max(W / src.width, H / src.height)
BIG = src.resize((round(src.width * s * 1.6), round(src.height * s * 1.6)), Image.LANCZOS)   # 확대용으로 크게
BTN = [W / 2, H / 2]                     # 이번 프레임에서 버튼이 화면 어디에 있는지(view가 갱신)
def view(z, cx=0.5, cy=0.5):
    bw, bh = BIG.size; cw, ch = bw / 1.6 / z, bh / 1.6 / z
    x0 = min(max(cx * bw - cw / 2, 0), bw - cw); y0 = min(max(cy * bh - ch / 2, 0), bh - ch)
    BTN[0] = (BX * bw - x0) / cw * W; BTN[1] = (BY * bh - y0) / ch * H
    return np.asarray(BIG.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)))

def stamp_img():
    f = ImageFont.truetype(FONT, 96 * 2); text = "ONE LAST ATTACK?"; tw = f.getlength(text)
    pw, ph = int(tw + 110), 230
    im = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, pw + 20, ph + 20), radius=30, fill=(255, 255, 255, 235), outline=RED + (255,), width=18)
    b = d.textbbox((0, 0), text, font=f); d.text(((im.width - b[0] - b[2]) / 2, (im.height - b[1] - b[3]) / 2), text, font=f, fill=RED + (255,))
    im = im.rotate(7, resample=Image.BICUBIC, expand=True); return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
STAMP = stamp_img()
rng = np.random.default_rng(12)
ROWS = [(int(rng.integers(0, H - 80)), int(rng.integers(20, 130)), int(rng.integers(-160, 160))) for _ in range(46)]
SPARK = [(rng.uniform(0, 2 * math.pi), rng.uniform(0.5, 1.2), rng.uniform(4, 11)) for _ in range(60)]

def shake(t, t0, amp, d):
    if t < t0 or t > t0 + d: return 0, 0
    u = (t - t0) / d; a = amp * (1 - u) ** 2; return a * math.sin(t * 97), a * math.cos(t * 71)

def frame(t):
    if t < T_GL0: a = view(1.0 + 0.07 * ease(t / T_GL0), BX, BY)   # 연기 발 3개가 다 보이게 살짝만 확대
    elif t < T_SLAM: a = view(1.07 + 0.03 * (t - T_GL0), BX, BY)
    else: a = view(1.10 - 0.08 * ease((t - T_SLAM) / 0.6) + 0.05 * ease((t - T_SLAM - 0.6) / (DUR - T_SLAM - 0.6)), BX, BY)
    a = a.copy()
    if T_GL0 <= t < T_GL1:                                          # 화면 찢김·색 갈라짐
        fi = int(t * 24)
        for j, (y, h, dx) in enumerate(ROWS):
            if (j + fi) % 3 == 0: a[y:y + h] = np.roll(a[y:y + h], dx, axis=1)
        sh = 12 + int(18 * math.sin((t - T_GL0) / (T_GL1 - T_GL0) * math.pi))
        a[..., 0] = np.roll(a[..., 0], sh, axis=1); a[..., 2] = np.roll(a[..., 2], -sh, axis=1)
    sx, sy = shake(t, T_GL0, 24, T_GL1 - T_GL0); sx2, sy2 = shake(t, T_SLAM, 52, 0.5); sx += sx2; sy += sy2
    if sx or sy: a = np.roll(np.roll(a, int(sy), axis=0), int(sx), axis=1)
    im = Image.fromarray(a).convert("RGBA")
    if t < T_SLAM and (int(t * 8) % 2 == 0):                       # 빨간 경보 깜빡임
        im.alpha_composite(Image.new("RGBA", im.size, RED + (int(70 if t < T_GL1 else 40),)))
    px, py = BTN[0] + sx, BTN[1] + sy
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if T_CH0 <= t < T_SLAM + 0.1:                                  # 버튼에 빛이 모임
        u = ease((t - T_CH0) / (T_SLAM - T_CH0)); r = 60 + 140 * u
        for k in range(6):
            rr = r * (1 + k * 0.25); d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=TEAL + (int(70 * u / (k + 1)),))
    if t >= T_SLAM:                                                # 충격파 고리 + 반짝이
        u = (t - T_SLAM) / 0.55
        if u < 1:
            R = 80 + 1500 * ease(u); wdt = int(70 * (1 - u) + 10)
            d.ellipse((px - R, py - R, px + R, py + R), outline=TEAL + (int(230 * (1 - u)),), width=wdt)
            R2 = R * 0.7; d.ellipse((px - R2, py - R2, px + R2, py + R2), outline=(255, 255, 255, int(160 * (1 - u))), width=max(4, wdt // 3))
        k = (t - T_SLAM) / 1.2
        if k < 1:
            for (ang, sp, sz) in SPARK:
                dist = 1100 * sp * ease(k); x, y = px + dist * math.cos(ang), py + dist * math.sin(ang)
                d.ellipse((x - sz, y - sz, x + sz, y + sz), fill=(255, 245, 200, int(230 * (1 - k))))
        im.alpha_composite(Image.new("RGBA", im.size, TEAL + (int(55 * math.exp(-(t - T_SLAM) * 1.5)),)))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))
    if T_STAMP <= t < T_SLAM + 0.35:                               # 빨간 도장 → 충격파에 날아감
        u = (t - T_STAMP) / 0.12; sc = 1.9 - 0.9 * ease(u) if u < 1 else 1.0
        al, dy, rot = min(1, u * 1.5), 0, 0
        if t > T_SLAM: v = (t - T_SLAM) / 0.35; al *= 1 - v; dy = -700 * v * v; rot = 25 * v; sc *= 1 + 0.3 * v
        st = STAMP.rotate(rot, resample=Image.BICUBIC, expand=True); st = st.resize((max(2, int(st.width * sc)), max(2, int(st.height * sc))), Image.LANCZOS)
        if al < 1: st.putalpha(st.getchannel("A").point(lambda v_: int(v_ * max(0, al))))
        im.alpha_composite(st, (int((W - st.width) / 2), int(H * 0.17 - st.height / 2 + dy)))   # 루미 머리 위
    if T_SLAM <= t < T_SLAM + 0.15: im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(240 * (1 - (t - T_SLAM) / 0.15)))))
    return im.convert("RGB")

if __name__ == "__main__":
    PREV = os.environ.get("PREVIEW")
    if PREV:
        for ts in PREV.split(","): frame(float(ts)).save(os.path.join(HERE, "preview", f"hook_{float(ts):04.2f}.png"))
        sys.exit()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print("hook", OUT)

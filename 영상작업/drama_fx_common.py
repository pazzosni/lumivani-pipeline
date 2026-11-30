# -*- coding: utf-8 -*-
# 미니 드라마 아이콘 연출 공용 도구 (EP.3~) — 그리기·알약 글자·매끈한 효과음
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "Inter-ExtraBold.otf")
FONT_B = os.path.join(HERE, "fonts", "Inter-Bold.otf")
DUR, OUT0 = 2.4, 2.15
FACE, RED, GREEN, BLUE, YEL, INK, GREY, TEALC = (245, 247, 250), (232, 60, 52), (46, 170, 90), (52, 110, 220), (245, 190, 30), (20, 24, 28), (150, 158, 168), (40, 160, 150)
SS = 2
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def pop_(u): u = max(0.0, min(1.0, u)); return 1 - math.exp(-7 * u) * math.cos(11 * u)
def F(s, p=FONT): return ImageFont.truetype(p, int(s))
def ctext(d, cx, cy, t, f, fill):
    b = d.textbbox((0, 0), t, font=f); d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), t, font=f, fill=fill)
def alpha(im, al):
    if al >= 1: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * max(0.0, al)))); return im
def scale(im, k): return im.resize((max(2, round(im.width * k)), max(2, round(im.height * k))), Image.LANCZOS)
def paste(out, im, x, y):
    x, y = int(round(x)), int(round(y)); W, H = out.size
    x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, W - x), min(im.height, H - y)
    if x1 <= x0 or y1 <= y0: return
    out.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))
def pill(text, size, fill, fg=(255, 255, 255)):
    f = F(size * SS); tw = f.getlength(text); bw, bh = int(tw + size * SS * 1.1), int(size * SS * 1.7)
    im = Image.new("RGBA", (bw + 12 * SS, bh + 12 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3 * SS, 3 * SS, bw + 9 * SS, bh + 9 * SS), radius=bh // 2, fill=fill + (255,), outline=(0, 0, 0, 255), width=3 * SS)
    ctext(d, im.width / 2, im.height / 2, text, f, fg + (255,))
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
def pill_at(out, text, size, fill, cx, cy, u, al=1.0):
    p = scale(pill(text, size, fill), 0.6 + 0.4 * pop_(u / 0.35))
    paste(out, alpha(p, min(1.0, u / 0.1) * al), cx - p.width / 2, cy - p.height / 2)
def shadow(out, x, y, w, h, r=30, a=130):
    sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 30, w + 30, h + 30), radius=r, fill=(0, 0, 0, a)); paste(out, sh.filter(ImageFilter.GaussianBlur(14)), x - 22, y - 16)
def blur(fr, b):
    return (fr.convert("RGB").filter(ImageFilter.GaussianBlur(b)) if b > 0.3 else fr.convert("RGB")).convert("RGBA")
def lerp(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
def check(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
    d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.35), (cx + r * 0.5, cy - r * 0.35)], fill=(255, 255, 255, 255), width=max(3, int(r * 0.25)), joint="curve")
def xmark(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,)); k = r * 0.42; w = max(3, int(r * 0.24))
    d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=(255, 255, 255, 255), width=w); d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=(255, 255, 255, 255), width=w)
def card_bg(W_, Hh, dark=False):
    im = Image.new("RGBA", (W_, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if dark: d.rounded_rectangle((0, 0, W_ - 1, Hh - 1), radius=int(min(W_, Hh) * 0.08), fill=(24, 28, 34, 235), outline=(255, 255, 255, 60), width=SS * 2)
    else: d.rounded_rectangle((0, 0, W_ - 1, Hh - 1), radius=int(min(W_, Hh) * 0.08), fill=(250, 250, 252, 250), outline=(200, 204, 212, 255), width=SS * 2)
    return im, d
def fade_out(t): return ease((t - OUT0) / (DUR - OUT0)) if t >= OUT0 else 0.0

# ---- 매끈한 효과음 도구(음마다 페이드, 이어 붙이지 않고 겹쳐 더함) ----
class Snd:
    def __init__(self, sr): self.sr = sr; self.x = np.zeros(int(sr * DUR), np.float32)
    def add(self, t0, s):
        k = int(self.sr * t0); s = s[:len(self.x) - k]; self.x[k:k + len(s)] += s.astype(np.float32)
    def win(self, n, a=0.3):
        w = np.ones(n, np.float32); k = max(1, int(n * a)); r = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))).astype(np.float32); w[:k] = r; w[-k:] = r[::-1]; return w
    def gl(self, f0, f1, d, amp):
        n = int(self.sr * d); t = np.arange(n) / self.sr; f = f0 + (f1 - f0) * t / d
        return np.sin(2 * np.pi * np.cumsum(f) / self.sr) * self.win(n) * amp
    def thud(self, amp):
        n = int(self.sr * 0.3); t = np.arange(n) / self.sr; s = np.sin(2 * np.pi * (120 - 60 * t / 0.3) * t) * np.exp(-t * 10)
        a = int(self.sr * 0.01); s[:a] *= np.linspace(0, 1, a); return s * amp
    def tick(self, amp):                                   # 부드러운 '톡'(타자) — 짧은 사인 + 창
        return self.gl(1800, 1700, 0.035, amp)

def sheet(popup, kinds, here):
    bg = Image.new("RGB", (1080, 1920), (150, 132, 112)); ImageDraw.Draw(bg).rectangle((0, 1100, 1080, 1920), fill=(120, 96, 70))
    ts = [0.15, 0.5, 0.8, 1.05, 1.3, 1.6, 2.0, 2.3]; sh = Image.new("RGB", (240 * len(ts), 427 * len(kinds)))
    for r, k in enumerate(kinds):
        for c, t in enumerate(ts): sh.paste(popup(bg, k, t).resize((240, 427)), (c * 240, r * 427))
    os.makedirs(os.path.join(here, "preview"), exist_ok=True); sh.save(os.path.join(here, "preview", "_icons_check.jpg"), quality=88)

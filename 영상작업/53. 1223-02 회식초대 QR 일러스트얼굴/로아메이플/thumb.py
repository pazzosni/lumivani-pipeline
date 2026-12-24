# -*- coding: utf-8 -*-
"""썸네일 1080x1920 (3:4 로 잘려도 y 240~1680 안에 다 보임).  run.py thumb.py"""
import os, math, numpy as np, build2 as b
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920; sl = 90
def half(n, w, bod, col, dim, hdim, x, rot):
    f = Image.new("RGBA", (W, H)); im = b.bgim(n, .85, 1.1); b.blit(f, "tb" + n, im, b.mat(x, H / 2, 0, 1.8, 1.8, im.width / 2, im.height / 2))
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for i in range(-3, 4): d.polygon([(x + i * 60 - 8, 0), (x + i * 60 + 8, 0), (x + i * 330 + 75, H), (x + i * 330 - 75, H)], col + (46,))
    f.alpha_composite(o.filter(ImageFilter.GaussianBlur(12)))
    b.BEAT[w] = (1., 0.); b.person(f, np.eye(3), .5, w, bod, x, 1020, 610, "firm", "listen", dim, hdim=hdim, rot=rot, amp=0., mouth=0); return f
def text(fr, t, y, w, c, st):
    s = b.fitsize(t, w, 400); m = b.wtext(t, s, c, st); b.blit(fr, t, m, b.mat(540, y, 0, 1, 1, m.width / 2, m.height / 2))
def art(fr, n, x, y, h, ang):
    im = Image.open(os.path.join(b.H_, "icons", n + ".png")).convert("RGBA"); q = Image.new("RGBA", (1120, 1120), (0, 0, 0, 0)); q.paste(im, (60, 60)); q = b.outline(q, 26); q = q.crop(q.getbbox()); b.blit(fr, "art" + n, q, b.mat(x, y, ang, h / q.height, h / q.height, q.width / 2, q.height / 2))
b.NF = 1113
fr = half("bg7", "D", "D_arms", (120, 180, 255), (.9, .96, 1.08), (.97, .99, 1.), 228, 6)
r = half("bg5", "C", "C_arms", (255, 210, 120), (1.05, .98, .9), (1., .98, .95), 852, -6)
m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(540 + sl, 0), (W, 0), (W, H), (540 - sl, H)], 255); fr.paste(r, (0, 0), m)
z = b.bolt(); b.blit(fr, "zb", z, b.mat(540, 790, 4, .72, 1.62, z.width / 2, z.height / 2))
art(fr, "ark", 190, 1165, 250, -6); art(fr, "maple", 890, 1165, 250, 6)
v = b.word("VS", 250, (255, 255, 255), 24, b.RED); b.blit(fr, "vs", v, b.mat(540, 1120, -5, 1, 1, v.width / 2, v.height / 2))
text(fr, S1 := "LOST ARK vs MAPLESTORY", 318, 1000, (255, 255, 255), 18)
text(fr, "RPG WAR", 1365, 900, b.YEL, 26); text(fr, "IS BACK?", 1572, 900, b.YEL, 26)
o = fr.convert("RGB"); o.save(os.path.join(b.H_, "final", "로아메이플_thumb.jpg"), quality=94)
c = Image.new("RGB", (1700, 1200), (128, 128, 128)); c.paste(o.resize((675, 1200), Image.LANCZOS), (0, 0)); c.paste(o.crop((0, 240, 1080, 1680)).resize((750, 1000), Image.LANCZOS), (695, 0)); c.paste(o.resize((200, 356), Image.LANCZOS), (1470, 0)); c.paste(o.crop((0, 240, 1080, 1680)).resize((200, 267), Image.LANCZOS), (1470, 400)); c.save(os.path.join(b.H_, "preview", "thumb.jpg"), quality=92)

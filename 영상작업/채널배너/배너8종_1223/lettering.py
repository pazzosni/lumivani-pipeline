import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops as C
FD, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
W, H, T = 2200, 620, "LUMIVANI"
def blur(m, r): return m.filter(ImageFilter.GaussianBlur(r))
def shift(m, dx, dy):
    o = Image.new("L", m.size, 0); o.paste(m, (dx, dy)); return o
def scale(m, k): return m.point(lambda v: int(min(255, v*k)))
def lay(font, size, stroke=0, rot=(0,)*8, dy=(0,)*8, track=0, only=None):
    f = ImageFont.truetype(os.path.join(FD, font), size)
    adv = [f.getlength(c)+track for c in T]; x = (W-(sum(adv)-track))/2
    out = Image.new("L", (W, H), 0)
    for i, c in enumerate(T):
        if only is None or i in only:
            t = Image.new("L", (W, H), 0)
            ImageDraw.Draw(t).text((x, H/2+dy[i]+size*.36), c, font=f, fill=255, stroke_width=stroke, anchor="ls")
            if rot[i]: t = t.rotate(rot[i], Image.BICUBIC, center=(x+adv[i]/2, H/2+dy[i]))
            out = C.lighter(out, t)
        x += adv[i]
    return out
def grad(top, bot, y0=150, y1=470):
    k = np.clip((np.arange(H)-y0)/(y1-y0), 0, 1)[:, None, None]
    a = np.array(top)*(1-k)+np.array(bot)*k
    return Image.fromarray(np.broadcast_to(a, (H, W, 3)).astype("uint8"), "RGB")
class Art:
    def __init__(s): s.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    def put(s, fill, m, op=1.0):
        if isinstance(fill, tuple): fill = Image.new("RGB", (W, H), fill)
        l = fill.convert("RGBA"); l.putalpha(scale(m, op) if op != 1 else m)
        s.im = Image.alpha_composite(s.im, l); return s
    def drop(s, m, dy=14, r=14, op=.45, col=(20, 14, 10)): return s.put(col, blur(shift(m, 0, dy), r), op)
    def save(s, n):
        b = s.im.getbbox(); s.im.crop(b).save(os.path.join(OUT, n+".png")); print(n, b)
def top(m, d, r=2): return blur(C.subtract(m, shift(m, 0, d)), r)
def bot(m, d, r=2): return blur(C.subtract(m, shift(m, 0, -d)), r)
def extrude(m, n, dx=0, dy=1):
    o = m.copy()
    for i in range(1, n+1): o = C.lighter(o, shift(m, dx*i, dy*i))
    return o
R = (-5, 4, -3, 5, -4, 4, -5, 5); D = (6, -10, 8, -6, 8, -10, 6, -6)
rnd = random.Random(7)
yy, xx = np.mgrid[0:H, 0:W]
# 1
a = Art(); P = ("TitanOne-Regular.ttf", 330); k = dict(rot=R, dy=D, track=26)
base = lay(*P, stroke=26, **k); ice = lay(*P, stroke=4, **k)
a.drop(extrude(base, 16)).put((139, 78, 32), extrude(base, 16)).put(grad((232, 170, 98), (205, 132, 62)), base)
a.put((255, 222, 165), top(base, 7), .7)
crumbs = Image.new("L", (W, H)); d = ImageDraw.Draw(crumbs)
for _ in range(1500):
    x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.choice((2, 3, 4)); d.ellipse((x-r, y-r, x+r, y+r), fill=255)
a.put((150, 86, 38), C.multiply(crumbs, C.subtract(base, ice)), .6)
a.put((170, 96, 44), blur(shift(ice, 0, 7), 4), .6).put((255, 250, 240), ice).put((222, 208, 196), bot(ice, 9, 3), .9)
for col in ((233, 84, 84), (38, 160, 154), (240, 178, 40)):
    s = Image.new("L", (W, H)); d = ImageDraw.Draw(s)
    for _ in range(330):
        x, y, t = rnd.randrange(W), rnd.randrange(H), rnd.random()*math.pi
        d.line((x, y, x+20*math.cos(t), y+20*math.sin(t)), fill=255, width=8)
    a.put(col, C.multiply(s, lay(*P, stroke=0, **k).filter(ImageFilter.MinFilter(9))))
a.save("01_쿠키")
# 2
a = Art(); P = ("LilitaOne-Regular.ttf", 370); k = dict(rot=(-3, 3, -2, 3, -3, 2, -2, 3), dy=(4, -6, 6, -4, 4, -6, 4, -4), track=26)
m = lay(*P, stroke=8, **k); o = lay(*P, stroke=22, **k)
a.drop(o, col=(10, 40, 80)).put((24, 86, 142), extrude(o, 14)).put(grad((150, 226, 250), (36, 134, 206)), m)
a.put((255, 255, 255), top(m, 12, 3), .6).put((14, 80, 150), bot(m, 12, 4), .6)
wav = Image.new("L", (W, H)); d = ImageDraw.Draw(wav)
edge = np.asarray(m) > 128; first = np.where(edge.any(0), edge.argmax(0), H)
for x in range(0, W, 3):
    if first[x] < 230:
        h = 40+20*math.sin(x/19)+9*math.sin(x/7.3); d.rectangle((x, first[x]-22, x+3, first[x]+h), fill=255)
snow = blur(wav, 9).point(lambda v: 255 if v > 118 else max(0, (v-100)*14))
a.put((30, 96, 160), blur(shift(snow, 0, 9), 5), .45).put((255, 255, 255), snow).put((186, 218, 240), bot(snow, 9, 4), .9)
a.save("02_눈덮인얼음")
# 3
a = Art(); P = ("VarelaRound-Regular.ttf", 330); k = dict(track=24)
for ids, c in (((0, 1, 2, 3), (40, 226, 214)), ((4, 5, 6, 7), (255, 190, 50))):
    m = lay(*P, stroke=3, only=ids, **k); g = lay(*P, stroke=12, only=ids, **k)
    a.put((22, 26, 38), blur(shift(g, 10, 20), 7), .6)
    a.put(c, blur(g, 46), .9).put(c, blur(g, 20), .8).put(tuple(int(v*.8) for v in c), g).put(c, m)
    a.put((255, 255, 246), blur(m.filter(ImageFilter.MinFilter(13)), 3), 1.5)
a.save("03_네온사인")
# 4
a = Art(); P = ("Chango-Regular.ttf", 262); k = dict(rot=R, dy=D, track=22)
o = lay(*P, stroke=22, **k); a.drop(o).put((120, 84, 58), extrude(o, 8)).put((255, 246, 228), o)
weave = Image.fromarray((((xx//3+yy//3) % 2)*255).astype("uint8"))
dots = Image.fromarray((((xx % 44-22)**2+(yy % 44-22)**2 < 64)*255).astype("uint8")); strip = Image.fromarray((((xx+yy) % 44 < 14)*255).astype("uint8"))
for i in range(8):
    m = lay(*P, stroke=6, only=(i,), **k); c = (27, 146, 142) if i % 2 == 0 else (232, 164, 32)
    a.put(c, m).put((255, 255, 255), C.multiply(m, dots if i % 2 == 0 else strip), .28).put((0, 0, 0), C.multiply(m, weave), .08)
    a.put((255, 255, 255), top(m, 7, 3), .5).put((60, 30, 10), bot(m, 8, 4), .5)
    inn = m.filter(ImageFilter.MinFilter(17)); ring = C.subtract(inn, inn.filter(ImageFilter.MinFilter(7)))
    ang = Image.fromarray((((xx+yy*1.0) % 26 < 16) & ((xx-yy) % 26 < 20)).astype("uint8")*255)
    a.put((255, 250, 236), C.multiply(ring, ang))
a.save("04_바느질천")
# 5
a = Art(); P = ("LuckiestGuy-Regular.ttf", 330)
sag = [int(-46+92*(1-((i-3.5)/3.5)**2)) for i in range(8)]; k = dict(rot=(-7, 3, -4, 2, -2, 4, -3, 7), dy=[s+30 for s in sag], track=34)
o = lay(*P, stroke=16, **k); m = lay(*P, stroke=0, **k)
f = ImageFont.truetype(os.path.join(FD, P[0]), P[1]); L0 = (W-sum(f.getlength(c)+34 for c in T))/2
rope = Image.new("L", (W, H)); d = ImageDraw.Draw(rope)
pts = [(x, H/2-104+(-46+92*(1-((x-W/2)/(W/2-L0))**2))) for x in range(int(L0)-60, int(W-L0)+60, 6)]
d.line(pts, fill=255, width=11, joint="curve")
a.drop(C.lighter(o, rope)).put((120, 80, 44), extrude(o, 10)).put((222, 178, 122), o)
a.put((190, 140, 86), C.multiply(o, Image.fromarray(((xx % 16 < 5)*255).astype("uint8"))), .45).put((250, 218, 168), top(o, 6), .7)
a.put(grad((255, 252, 240), (255, 240, 208)), m).put((196, 150, 96), top(m, 7, 3), .8)
a.put((206, 60, 52), rope).put((255, 150, 130), top(rope, 4, 1), .8)
for i in range(8):
    x = L0+sum(f.getlength(c)+34 for c in T[:i])+(f.getlength(T[i])+34)/2-17; y = H/2-104-46+92*(1-((x-W/2)/(W/2-L0))**2)
    p = Image.new("L", (W, H)); ImageDraw.Draw(p).rounded_rectangle((x-10, y-30, x+10, y+34), 6, fill=255)
    a.put((60, 34, 16), blur(shift(p, 3, 6), 4), .5).put((27, 146, 142) if i % 2 == 0 else (232, 164, 32), p).put((255, 255, 255), top(p, 5, 1), .6)
a.save("05_골판지매달기")
# 6
a = Art(); P = ("TitanOne-Regular.ttf", 340); k = dict(track=18)
o = lay(*P, stroke=20, **k); m = lay(*P, **k)
a.drop(o, dy=18).put((22, 30, 70), extrude(o, 14)).put((255, 250, 235), o)
night = grad((92, 84, 190), (26, 32, 92)); day = grad((255, 214, 74), (250, 134, 40))
cut = Image.new("L", (W, H)); ImageDraw.Draw(cut).polygon(((0, 0), (W/2+150, 0), (W/2-150, H), (0, H)), fill=255)
a.put(night, m).put(day, C.multiply(m, cut))
st = Image.new("L", (W, H)); d = ImageDraw.Draw(st)
for _ in range(150):
    x, y, r = rnd.randrange(W//2, W), rnd.randrange(H), rnd.choice((4, 5, 9)); q = r*.28
    d.polygon([(x, y-r*2), (x+q, y-q), (x+r*2, y), (x+q, y+q), (x, y+r*2), (x-q, y+q), (x-r*2, y), (x-q, y-q)], fill=255)
a.put((255, 240, 170), C.multiply(C.multiply(st, m), C.invert(cut)))
ray = Image.new("L", (W, H)); d = ImageDraw.Draw(ray)
for t in range(0, 360, 12): d.polygon([(300, 60)]+[(300+2600*math.cos(math.radians(t+e)), 60+2600*math.sin(math.radians(t+e))) for e in (0, 6)], fill=255)
a.put((255, 244, 170), C.multiply(C.multiply(ray, m), cut), .5).put((255, 255, 255), top(m, 9, 2), .6).put((40, 20, 40), bot(m, 9, 4), .4)
a.save("06_낮과밤")
# 7
a = Art(); P = ("BagelFatOne-Regular.ttf", 350); k = dict(rot=R, dy=[v*2 for v in D], track=14)
o = lay(*P, stroke=16, **k); m = lay(*P, stroke=5, **k)
t = np.clip((np.arange(W)-W*.25)/(W*.5), 0, 1)[None, :, None]
g = Image.fromarray(np.broadcast_to(np.array((26, 190, 206))*(1-t)+np.array((140, 74, 214))*t, (H, W, 3)).astype("uint8"), "RGB")
a.drop(o, col=(8, 12, 50)).put((255, 255, 255), o).put(g, m)
a.put((10, 16, 80), bot(m, 34, 14), .55).put((255, 255, 255), top(m, 26, 9), .75)
gl = Image.new("L", (W, H)); d = ImageDraw.Draw(gl)
for _ in range(210):
    x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.randrange(5, 17); d.ellipse((x-r, y-r, x+r, y+r), outline=255, width=3); d.ellipse((x-r*.5, y-r*.5, x-r*.1, y-r*.1), fill=255)
a.put((255, 255, 255), C.multiply(gl, m), .75)
n = m.filter(ImageFilter.MinFilter(21)); a.put((255, 255, 255), blur(C.subtract(n, shift(n, 5, 13)), 1.5), .9)
a.save("07_비눗방울")
# 8
a = Art(); P = ("Bangers-Regular.ttf", 400); k = dict(track=24, dy=(26, 18, 10, 3, -3, -10, -18, -26))
def sl(m): return m.transform((W, H), Image.AFFINE, (1, .2, -.2*H/2, 0, 1, 0), Image.BICUBIC)
o = sl(lay(*P, stroke=20, **k)); m = sl(lay(*P, stroke=2, **k)); e = extrude(o, 26, -1, 1)
a.drop(e).put((14, 92, 96), e).put((28, 24, 40), o).put(grad((255, 226, 70), (255, 138, 28)), m)
ht = Image.fromarray(((((xx+(yy//22 % 2)*11) % 22-11)**2+(yy % 22-11)**2 < np.clip((yy-300)/5.2, 0, 60))*255).astype("uint8"))
a.put((236, 84, 30), C.multiply(ht, m), .75).put((255, 255, 235), top(m, 10, 1), .9)
sp = Image.new("L", (W, H)); d = ImageDraw.Draw(sp)
for y, l in ((250, 150), (320, 230), (392, 120)):
    x = m.getbbox()[0]-34; d.polygon(((x-l, y), (x-10-(y-250)*.2, y-9), (x-10-(y-250)*.2, y+9)), fill=255)
a.put((255, 250, 235), sp).save("08_만화질주")

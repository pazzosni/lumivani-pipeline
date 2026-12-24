# -*- coding: utf-8 -*-
"""1224-01 자석장난감 뉴스 (로아메이플 그림체).  run.py build.py sheet 이름 t,t,.. 칸수 너비 | make | audio"""
from people import *
EP = "1224-01"; BLUE = (90, 160, 255)
@lru_cache(None)
def bgim(n): return Image.open(os.path.join(H_, "그림", n + ".png")).convert("RGBA")
def bg(fr, M, n): im = bgim(n); s = 1.055 * W / im.width; put(fr, M, n, im, 540, 960, max(s, 1.055 * H / im.height))
def P3(fr, M, k, x, y, w, ang=0.): im = bgim(k); put(fr, M, k, im, x, y, w / im.width, ang)
def desk(fr, M, y=1330): im = bgim("desk"); s = 1300 / im.width; blit(fr, "desk", im, M @ mat(540, y, 0, s, s, im.width / 2, PK["desk"]["top"]))
def beams(fr, col, t, k=1.):
    o = Image.new("RGBA", (270, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for i in range(5): x = 27 + i * 54; a = .4 * sin(t * 2.6 + i * 1.7); d.polygon([(x - 3, 40), (x + 3, 40), (x + 400 * a + 26, 480), (x + 400 * a - 26, 480)], col + (int(34 * k),))
    fr.alpha_composite(o.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR))
new = lambda: Image.new("RGBA", (W, H), (0, 0, 0, 255))
def tip(fr, t, t0, n, a, b=None):                                      # 노란 번호 줄
    if t < t0: return
    im = tipim(n, a, b); put(fr, I3, ("tip", n), im, 540, 405, slamk(t - t0), 0, min(1, (t - t0) / .05 + .2))
@lru_cache(None)
def tipim(n, a, b):
    h = 210 if b else 160; im = grad(980, h, (255, 230, 70), (255, 196, 10), 24).copy(); d = ImageDraw.Draw(im); d.rounded_rectangle([3, 3, 976, h - 4], 24, None, (255, 255, 255), 7); d.ellipse([22, h / 2 - 66, 154, h / 2 + 66], INK); d.text((88, h / 2), n, (255, 222, 40), font(100), "mm")
    s = fitsize(a, 780, 92); d.text((178, h / 2 - (42 if b else 0)), a, INK, font(s), "lm")
    if b: d.text((178, h / 2 + 50), b, (190, 8, 20), font(fitsize(b, 780, 74)), "lm")
    return im
# ---------------- 장면 ----------------
BT = 1.0                                                               # 상자가 터지는 순간
HB = [(-2.75, 1., 1.), (-2.2, 1.15, 1.7), (-1.75, .8, 1.1), (-1.3, 1.1, 2.3), (-.9, .95, 1.2), (-.35, .75, 1.5), (2.75, 1.05, 1.9), (.5, .9, 1.2)]
def hookbox(fr, M, t, x, y, w):
    pre = t < BT; j = (7 + 20 * ease(t / BT)) if pre else 0; dx = j * sin(t * 83); a = (1.5 + 5 * t) * sin(t * 61) if pre else 0; k = w / 1000
    if pre:
        up = 26 * ease((t - .3) / .6) * abs(sin(t * 38)); prop(fr, M, "box", x + dx, y + 100 * k, w, a * .5); prop(fr, M, "lid", x + dx, y - (285 + up) * k - 45 * k, w * 1.06, a)
    else:
        u = t - BT; prop(fr, M, "box", x, y + 100 * k, w * (1 + .12 * math.exp(-u * 12))); prop(fr, M, "boxin", x, y - 325 * k, w)
        if u < .8: prop(fr, M, "lid", x + 520 * u, y - 330 * k - 1700 * u + 1500 * u * u, w * 1.06 * (1 + u), 420 * u)
def s0(fr, t):
    z = 1.0 + .05 * punch(t, 0.02, .14) + .06 * punch(t, BT, .12); M = look(z, 560, 760, 5 + shake(t, BT, 46, .5), t); bg(fr, M, "bg_studio"); redalert(fr, t, .75)
    w, h = 580, 620; p = panel(w, h, "GIFT ALERT"); g = .5 + .5 * sin(2 * pi * 1.25 * t); d = ImageDraw.Draw(p); d.rectangle([8, 92, w - 8, h - 8], (70 + int(60 * g), 6, 16)); edge(p); show(fr, M, p, 748, 640, t, -1, 2)
    person(fr, M, t, "C", "C_stop", 262, 1000, 425, "wow", "talk", flip=True, amp=1.25); desk(fr, M)
    bx, by = 748, 790; hookbox(fr, M, t, bx, by, 400)
    if t < BT:
        q = .5 + .5 * sin(t * 40); prop(fr, M, "warn", 748, 448, 118 + 14 * q)
    else:
        u = t - BT; tx, ty, D = 748, 520, 130
        for i, (an, ds, sz) in enumerate(HB):
            fx, fy = bx + cos(an) * 640 * ds * min(1.25, sz), by - 120 + sin(an) * 620 * ds; a = 1 - (1 - min(1, u / .3)) ** 3; b = ease((u - .30) / .20) ** 2; cx, cy = tx + CL8[i][0] * D, ty + CL8[i][1] * D
            x, y = (bx + (fx - bx) * a) * (1 - b) + cx * b, (by - 120 + (fy - by + 120) * a) * (1 - b) + cy * b; r = (60 + (D * 1.5 * sz - 60) * a) * (1 - b) + D * 1.03 * b; q = 1 + .09 * math.exp(-max(0, u - .5) * 9) * cos((u - .5) * 45) if u > .5 else 1
            prop(fr, M, "ball", tx + (x - tx) * q, ty + (y - ty) * q, r, 200 * u if u < .5 else 0)
        if .5 < u < .85: ring(fr, M, tx, ty, 150 + 700 * (u - .5), (255, 240, 120), 1 - (u - .5) / .35, 16)
        flash(fr, t, BT, (255, 255, 255), .1, 215)
def s1(fr, t):
    a, b = cap(1, 1) - .05, cap(1, 3) - .05; M = look(1.02 + .05 * (t - ST[1]) / 5 + .03 * punch(t, b), 540, 820, shake(t, a, 16) + shake(t, b, 22), t); bg(fr, M, "bg_studio"); beams(fr, BLUE, t, .8)
    person(fr, M, t, "C", "C_show", 225, 1100, 320, "ser", "talk", flip=True); desk(fr, M, 1350)
    p = panel(960, 470, "MAGNETIC FIDGET BALLS"); edge(p); show(fr, M, p, 540, 520, t, ST[1] - .02)
    if t > ST[1] + .1: prop(fr, M, "case", 735, 560, 400 * pop((t - ST[1] - .1) / .25), 4); cluster(fr, M, 285, 545, 98 * pop((t - ST[1] - .16) / .25), t, ST[1] + .3)
    if t >= a: put(fr, M, "sets", setsim(), 720, 866, slamk(t - a) * .98, 0)
    stampin(fr, M, t, b, "RECALLED", 715, 610, 104, -8)
    if t > cap(1, 4): put(fr, M, "shein", soldim(), 720, 1008, pop((t - cap(1, 4)) / .2))
@lru_cache(None)
def setsim():
    im = grad(620, 210, (236, 34, 42), (150, 4, 14), 20).copy(); d = ImageDraw.Draw(im); d.rounded_rectangle([3, 3, 616, 206], 20, None, (255, 255, 255), 7); d.text((310, 78), "6,979 SETS", (255, 255, 255), font(100), "mm"); d.text((310, 164), "RECALLED", (255, 222, 40), font(70), "mm"); return im
@lru_cache(None)
def soldim(): im = grad(520, 86, (255, 255, 255), (222, 228, 238), 14).copy(); ImageDraw.Draw(im).text((260, 43), "SOLD ON SHEIN", INK, font(56), "mm"); return im
@lru_cache(None)
def dcard(m, d_, n):
    im = grad(310, 330, (255, 255, 255), (224, 229, 238), 24).copy(); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, 309, 104], 24, RED); d.rectangle([0, 60, 309, 104], RED); d.text((155, 54), m, (255, 255, 255), font(78), "mm"); d.text((155, 196), d_, INK, font(150), "mm"); d.text((155, 298), "WARNING " + n, (190, 8, 20), font(40), "mm"); return im
def s2(fr, t):
    q = (cap(2, 0) + .12, cap(2, 1), cap(2, 3) - .05); M = look(1.04 + .06 * (t - ST[2]) / 3 , 540, 860, sum(shake(t, a, 20) for a in q), t); bg(fr, M, "bg_store"); person(fr, M, t, "E", "E_mic", 540, 1100, 420, "ser", "talk")
    for i, (a, c) in enumerate(zip(q, (("OCT", "29", "1"), ("NOV", "19", "2"), ("DEC", "10", "3")))):
        if t >= a: put(fr, I3, c, dcard(*c), 210 + i * 330, 475, slamk(t - a) * .98, (-3, 1, 3)[i])
def s3(fr, t):
    b = cap(3, 1) - .04; M = look(1.05 + .16 * punch(t, b, .14), 540, 830, 0, t); bg(fr, M, "bg_living"); person(fr, M, t, "A", "A_ball", 540, 980, 480, "calm" if t < b else "wow", "talk", rot=5 * sin(t * 3), amp=1.2)
    if t > b: put(fr, I3, "soft", bub("SOFT? SQUISHY?"), 540, 395, pop((t - b) / .22), wob(t, .8, 2.5))
@lru_cache(None)
def bub(s):
    f = font(76); w = int(f.getlength(s)) + 100; im = Image.new("RGBA", (w, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for g, c in ((0, (0, 0, 0)), (8, (255, 255, 255))): d.rounded_rectangle([g, g, w - g, 140 - g], 56, c); d.polygon([(w * .5 - 40 + g, 130), (w * .5 + 40 - g, 130), (w * .5, 184 - g * 2)], c)
    d.text((w / 2, 70), s, INK, f, "mm"); return im
XG = (475, 758)                                                        # 엑스레이 그림 속 장 위치(1000x1240 기준)
def xray(fr, M, t, x, y, w, ang, t0, hit, danger=None):
    k = w / 1000; im = ic("xray"); s = pop((t - t0) / .25) if t < t0 + .25 else 1; put(fr, M, "xray", im, x, y, k * s, ang)
    Q = M @ mat(x, y, ang, k * s, k * s, 500, 620); r = 62
    if t > t0 + .15:
        if t < hit: a = ease((t - hit + .32) / .32) ** 3; e = 1 - a; f = lambda i: ((390 + 90 * (1 - e), 720 + (sin(t * 5) * 14) * e), (610 - 45 * (1 - e), 905 - 90 * (1 - e) + sin(t * 5 + 2) * 14 * e))[i]
        else: q = 20 * math.exp(-(t - hit) * 9) * sin((t - hit) * 60); f = lambda i: ((480 - q, 762), (565 + q, 815))[i]
        for i in (0, 1):
            X, Y = f(i)
            if t < hit: ring(fr, Q, X, Y, 78 + 16 * sin(t * 9 + i), (255, 222, 40), .7, 7)
            prop(fr, Q, "ball", X, Y, 2 * r)
        if danger is not None and t > danger:
            for j in range(3): u = ((t - danger) * 1.3 + j / 3) % 1; ring(fr, Q, 522, 788, 90 + 230 * u, (255, 40, 40), (1 - u), 16)
        elif t > hit: u = (t - hit) / .4; ring(fr, Q, 522, 788, 80 + 260 * u, (255, 230, 90), max(0, 1 - u), 14)
def s4(fr, t):
    hit = cap(4, 4) + .12; a = cap(4, 1) - .04; M = look(1.03 + .04 * (t - ST[4]) / 4 + .10 * punch(t, hit, .1), 600, 800, shake(t, hit, 30, .35), t); bg(fr, M, "bg_hosp"); person(fr, M, t, "D", "D_show", 285, 1060, 385, "ser", "talk", flip=True)
    if t < cap(4, 2) - .05:
        p = panel(560, 640, "INSIDE THE BALL"); edge(p); show(fr, M, p, 762, 690, t, ST[4], 2); prop(fr, M, "ball", 762, 745, 350)
        if t > a:                                                      # 속에 든 자석: 반으로 잘린 공
            put(fr, M, "mag", magnet(), 762, 745, slamk(t - a), wob(t, .5, 5)); [ring(fr, M, 762, 745, 175 + 130 * (((t - a) * 1.6 + j / 2) % 1), (255, 222, 40), 1 - ((t - a) * 1.6 + j / 2) % 1, 10) for j in (0, 1)]
    else: xray(fr, M, t, 768, 730, 590, 2, cap(4, 2) - .05, hit)
@lru_cache(None)
def magnet():
    im = Image.new("RGBA", (300, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([4, 4, 296, 166], 26, (255, 255, 255)); d.rounded_rectangle([14, 14, 286, 156], 18, (214, 24, 36)); d.rectangle([150, 14, 268, 156], (200, 208, 220)); d.rounded_rectangle([200, 14, 286, 156], 18, (200, 208, 220)); d.text((82, 85), "N", (255, 255, 255), font(100), "mm"); d.text((218, 85), "S", INK, font(100), "mm"); return im
def s5(fr, t):
    a, b = cap(5, 0) + .3, cap(5, 2) - .02; M = look(1.02 + .10 * punch(t, a) + .10 * punch(t, b), 540, 800, shake(t, a, 18) + shake(t, b, 34, .4), t); bg(fr, M, "bg_hosp"); xray(fr, M, t, 745, 730, 610, -2, ST[5] - 1, ST[5] - 1, a); redalert(fr, t, 1.); person(fr, M, t, "D", "D_stop", 262, 1075, 305, "firm", "talk")
    stampin(fr, I3, t, b, "DEADLY", 680, 455, 140, -6, (255, 255, 255), RED)
def s6(fr, t):
    a, b, c = cap(6, 2) - .06, cap(6, 3) - .04, cap(6, 4) - .02; M = look(1.02 + .04 * (t - ST[6]) / 4 + .04 * punch(t, c), 540, 860, shake(t, b, 16) + shake(t, c, 24), t); bg(fr, M, "bg_studio"); beams(fr, BLUE, t, .6); person(fr, M, t, "C", "C_clasp" if t < a else "C_stop", 540, 1120, 400, "ser" if t < c else "firm", "talk"); desk(fr, M, 1360)
    if t < a: put(fr, M, "noinj", noinj(), 540, 440, pop((t - ST[6]) / .24))
    elif t < c: put(fr, M, "tmr", tmr(), 540, 440, pop((t - a) / .22)); prop(fr, M, "box", 190, 485, 150); prop(fr, M, "lid", 190, 400, 160, wob(t, .3, 3)); slam(fr, M, t, b, "TOMORROW", 610, 480, 118, YEL, 14)
    else: put(fr, M, "do", tonight(), 540, 445, slamk(t - c) * .94, -2)
@lru_cache(None)
def noinj(): im = grad(960, 290, (30, 66, 140), (10, 24, 60), 26).copy(); d = ImageDraw.Draw(im); d.rounded_rectangle([3, 3, 956, 286], 26, None, (255, 255, 255), 8); d.text((480, 98), "NO INJURIES", (255, 255, 255), font(116), "mm"); d.text((480, 212), "REPORTED SO FAR", (170, 205, 255), font(84), "mm"); return im
@lru_cache(None)
def tmr(): im = grad(960, 330, (236, 34, 42), (140, 4, 14), 26).copy(); d = ImageDraw.Draw(im); d.rounded_rectangle([3, 3, 956, 326], 26, None, (255, 255, 255), 8); d.text((620, 82), "KIDS OPEN GIFTS", (255, 255, 255), font(66), "mm"); return im
@lru_cache(None)
def tonight(): im = grad(960, 290, (255, 230, 70), (255, 190, 5), 26).copy(); d = ImageDraw.Draw(im); d.rounded_rectangle([3, 3, 956, 286], 26, None, INK, 12); d.text((480, 145), "DO THIS TONIGHT", INK, font(fitsize("DO THIS TONIGHT", 860, 140)), "mm"); return im
def s7(fr, t):
    a = cap(7, 1); c = cap(7, 2); M = look(1.03 + .05 * (t - ST[7]) / 3, 540, 880, 0, t); bg(fr, M, "bg_store"); person(fr, M, t, "E", "E_mic2", 245, 1090, 345, "ser", "talk")
    im = ic("phone").copy(); d = ImageDraw.Draw(im); d.rectangle([44, 130, 716, 250], (12, 60, 130)); d.text((380, 190), "CPSC.GOV/RECALLS", (255, 255, 255), font(58), "mm"); d.rounded_rectangle([76, 290, 684, 400], 55, (255, 255, 255), (12, 60, 130), 8); q = "magnetic balls"; n = int(max(0, min(1, (t - a) / 1.0)) * len(q)); d.text((112, 345), q[:n] + ("|" if int(t * 4) % 2 or n < len(q) else ""), INK, fontb(60), "lm")
    if t > c + .1:
        u = pop((t - c - .1) / .25); y = int(440 + 60 * (1 - u)); d.rounded_rectangle([76, y, 684, y + 400], 34, (255, 255, 255), RED, 10); im.alpha_composite(cl_im(), (110, y + 40)); d.rounded_rectangle([370, y + 50, 650, y + 130], 14, RED); d.text((510, y + 90), "RECALL", (255, 255, 255), font(58), "mm"); d.text((370, y + 190), "Magnetic", INK, fontb(54), "lm"); d.text((370, y + 255), "fidget balls", INK, fontb(50), "lm"); d.text((370, y + 335), "27-124", (12, 60, 130), font(54), "lm")
    put(fr, M, ("ph", t), im, 745, 850, .52 * pop((t - ST[7] - .05) / .25), 4); MIP.clear() if len(MIP) > 230 else None; tip(fr, t, ST[7] + .06, "1", "SEARCH EVERY TOY", "CPSC.GOV/RECALLS")
@lru_cache(None)
def cl_im(): im = Image.new("RGBA", (240, 300), (0, 0, 0, 0)); cluster(im, I3, 120, 152, 78); return im
def s8(fr, t):
    a, b = cap(8, 2) - .05, cap(8, 3); z = b - .06; M = look(1.03 + .05 * (t - ST[8]) / 3, 540, 880, shake(t, z, 16), t); bg(fr, M, "bg_store"); person(fr, M, t, "E", "E_mic", 235, 1090, 340, "wow" if t < a else "ser", "talk")
    X, Y, w = 735, 880, 440; prop(fr, M, "bagback", X, Y, w)
    for i, (p, q) in enumerate(CL8):
        u = min(1, max(0, (t - a - i * .05) / .24)); D = 92; x0, y0 = X + p * D, 700 + q * D * .9; x1, y1 = X + (-1.35 + (i % 4) * .9) * D * .98, Y + 175 - (i // 4) * D * .85
        prop(fr, M, "ball", x0 + (x1 - x0) * u, y0 + (y1 - y0) * u * u - 90 * sin(pi * u), D)
    prop(fr, M, "bagfront", X, Y, w); tip(fr, t, ST[8] + .06, "2", "TAKE THEM AWAY"); stampin(fr, M, t, b + .1, "GET A REFUND", 700, 590, 70, -5)
def s9(fr, t):
    a, b = cap(9, 3) - .04, cap(9, 4) - .02; M = look(1.03 + .05 * (t - ST[9]) / 4 + .12 * punch(t, a), 540, 860, shake(t, a, 26) + shake(t, b, 16), t); bg(fr, M, "bg_er"); redalert(fr, t, .7); person(fr, M, t, "D", "D_stop" if t > a else "D_show", 540, 1100, 420, "ser" if t < a else "firm", "talk"); tip(fr, t, ST[9] + .06, "3", "GO TO THE ER NOW"); stampin(fr, M, t, b, "DON'T WAIT", 540, 580, 110, -5)
@lru_cache(None)
def board(n):
    im = panel(960, 560, "CHECK BEFORE CHRISTMAS"); d = ImageDraw.Draw(im)
    for i, s in enumerate(("SEARCH EVERY TOY", "TAKE MAGNET BALLS AWAY", "SWALLOWED ONE? GO TO ER")):
        if i < n: y = 118 + i * 144; d.rounded_rectangle([28, y, 932, y + 126], 18, (255, 255, 255)); d.ellipse([44, y + 13, 144, y + 113], RED); d.text((94, y + 63), str(i + 1), (255, 255, 255), font(76), "mm"); d.text((168, y + 63), s, INK, font(fitsize(s, 740, 76)), "lm")
    return edge(im)
def boardsc(fr, t, M, n, t0): show(fr, M, board(n), 540, 565, t, t0); 
def s10(fr, t):
    n = sum(t > ST[10] + .15 + i * .42 for i in range(3)); c = cap(10, 3) - .03; M = look(1.02 + .04 * (t - ST[10]) / 4, 540, 860, shake(t, c, 14), t); bg(fr, M, "bg_studio"); beams(fr, BLUE, t, .6); person(fr, M, t, "C", "C_show", 270, 1118, 258, "ser", "talk", flip=True); desk(fr, M, 1375); boardsc(fr, t, M, n, ST[10])
    if t > c: prop(fr, M, "save", 720, 1020, 220 * pop((t - c) / .25) * (1 + .05 * sin(t * 12)), wob(t, .5, 5))
def s11(fr, t):
    c = cap(11, 0); M = look(1.05 + .05 * (t - ST[11]) / 4, 540, 860, 0, t); bg(fr, M, "bg_studio"); beams(fr, BLUE, t, .6); person(fr, M, t, "C", "C_clasp", 270, 1118, 258, "ser" if t < cap(11, 2) else "calm", "talk"); desk(fr, M, 1375); boardsc(fr, t, M, 3, ST[11] - 1); k = 1 + .06 * sin(t * 12)
    prop(fr, M, "share", 610, 1020, 200 * pop((t - c + .02) / .25) * k, wob(t, .5, 5)); prop(fr, M, "save", 850, 1020, 200 * k, wob(t, .5, 5, 2))
SC = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]; NM = dict(C=("ANCHOR", False), E=("REPORTER", False), A=("A DAD", True), D=("DOCTOR", True))
def scene(i, t): fr = new(); SC[i](fr, t); return fr
def frame(i):
    t = i / FPS; k = max(j for j in range(len(SC)) if ST[j] <= t + 1e-6); near = [b for b in (k, k + 1) if 0 < b < len(SC) and abs(t - ST[b]) < .11]; fr = wipe(lambda: scene(near[0] - 1, t), lambda: scene(near[0], t), t, ST[near[0]]) if near else scene(k, t)
    w = LN[k]["who"]; same = k and LN[k - 1]["who"] == w; hud(fr, t, *NM[w], t0=-1 if same or not k else ST[k]); subs(fr, t); return fr
def mix():
    s = Snd(); A = s.add; A(0, s.beep(740, .1), .06); A(.18, s.beep(988, .1), .06)
    for i in range(12): A(i * .085, s.nm(s.bp(s.nz(.05), 90, 900) * np.exp(-s.X(.05) * 60)), .10 + .012 * i)
    A(0, s.sl(60, 180, 1.0, .3)[::1], .05); A(BT, s.boom(), .40); A(BT, s.rip(), .26); A(BT + .5, s.clack(), .42); A(BT + .53, s.clack(), .3); s.sting(ST[1] - .32, .085); s.bed(.055, ST[1], TOTAL - .1)
    for b in ST[1:-1]: A(b - .15, s.swish(), .15)
    bo = lambda q, a=.26: A(q, s.boom(), a)
    bo(cap(1, 1) - .05); bo(cap(1, 3) - .05, .32); A(cap(1, 4), s.popn(), .13); [bo(q, .26) for q in (cap(2, 0) + .12, cap(2, 1), cap(2, 3) - .05)]; A(cap(3, 1), s.popn(), .16)
    A(ST[4], s.popn(), .12); bo(cap(4, 1) - .04, .2); h = cap(4, 4) + .12; A(h - .3, s.swish(.3), .1); A(h, s.clack(), .5); A(h + .03, s.clack(), .35); bo(h, .2)
    a = cap(5, 0) + .3; bo(a, .24); [A(a + i * .4, s.beep(660, .1), .05) for i in range(4)]; bo(cap(5, 2), .34); A(ST[6] + .02, s.popn(), .12); bo(cap(6, 3) - .04, .2); bo(cap(6, 4) - .02, .32)
    for i in (7, 8, 9): bo(ST[i] + .06, .22); A(ST[i] + .06, s.ton(1320, .4, 8), .06)
    [A(cap(7, 1) + i * .072, s.tick(1500 + 300 * (i % 3)), .10) for i in range(14)]; A(cap(7, 2) + .1, s.ton(1568, .4, 9), .08); a = cap(8, 2) - .05; [A(a + .22 + i * .05, s.tick(700), .14) for i in range(8)]; A(a + .5, s.zipp(.28), .14); bo(cap(8, 3) + .1, .18); bo(cap(9, 3) - .04, .32); bo(cap(9, 4) - .02, .2)
    [A(ST[10] + .15 + i * .42, s.popn(), .14) for i in range(3)]; A(cap(10, 3), s.ton(1047, .4, 8) + s.ton(1568, .4, 8), .05); A(cap(11, 0), s.popn(), .15); return s.o
if __name__ == "__main__": main(frame, mix, EP)

# -*- coding: utf-8 -*-
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 틀 import *
O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "틀")
WHITE = (.80, .79, .75); STEEL = (.30, .28, .26); RUST = (.30, .15, .09); BLK = (.035, .035, .037); GRAY = (.36, .38, .39); GLASS = (.07, .085, .09)
RX, RY = 1.8, .78      # 들어 올리는 고리 네 개의 자리
def h3(q): return torch.frac(torch.sin((q * T(127.1, 311.7, 74.7)).sum(-1)) * 43758.5453)
def noi(p, k=1, oc=4):
    o = 0; a = .5
    for i in range(oc):
        q = p * k; b = q.floor(); f = q - b; f = f * f * (3 - 2 * f); v = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): v = v + h3(b + T(dx, dy, dz)) * (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
        o = o + a * v; a /= 2; k *= 2.03
    return o
def paint(p, seed=0, hz=1.0, streak=()):
    """낡은 흰 도장: 큰 얼룩, 세로 빗물 자국, 정해진 자리의 녹물. p는 물체 좌표"""
    c = T(*WHITE).expand(len(p), 3).clone(); q = p + seed
    c = c * (.80 + .36 * noi(q, 1.6, 5))[:, None]; v = noi(q * T(9, 9, .5), 1, 3); c = c * (1 - .26 * ((v - .47) * 5).clamp(0, 1))[:, None]
    lo = ((-p[:, 2] - hz * .62) / (.38 * hz)).clamp(0, 1) * noi(q, 6, 3) * 1.3; c = c * (1 - lo[:, None]) + T(.36, .31, .25) * lo[:, None]
    r = torch.zeros(len(p), device=G)
    for x, z, w, L in streak: d = (z - p[:, 2]); r = torch.maximum(r, torch.exp(-((p[:, 0] - x + .02 * torch.sin(d * 9)) / w) ** 2) * (d > 0) * (1 - d / L).clamp(0, 1))
    ch = ((noi(q, 14, 3) - .60) * 14).clamp(0, 1) * .7; r = torch.maximum(r * (.5 + noi(q, 9, 2)), ch * (noi(q, 1.1, 2) > .5)).clamp(0, .8)[:, None]
    return c * (1 - r) + T(.40, .23, .13) * r
def cabin(s, z=0, sq=0, door=0, ring=True, dark_in=False):
    """z = 발판 밑면 높이, sq = 스프링이 눌린 길이, door = 0 닫힘..1 열림"""
    b = z + .50 - sq; x0 = s.off; s.at(x0[0], x0[1], x0[2] + b)
    dx = 1.34 * door
    hh = T(2.1, 1.0, 1.0) - .13
    def body(p):
        q = p.abs() - hh; d = ln(q.clamp(min=0)) + q.amax(-1).clamp(max=0) - .13
        q = p.abs() - (T(2.04, .94, .94) - .08); inn = ln(q.clamp(min=0)) + q.amax(-1).clamp(max=0) - .08
        if door > 0:
            q = (p - T(0, -1.0, -.03)).abs() - T(.62, .3, .86); cut = ln(q.clamp(min=0)) + q.amax(-1).clamp(max=0) - .03; d = torch.maximum(d, -inn); d = torch.maximum(d, -cut)
        return d
    def bc(p, n):
        c = paint(p, 3.3, 1, ((-1.72, .42, .02, .7), (-1.0, .42, .015, .5), (1.05, .42, .02, .9), (1.7, .42, .015, .4), (-1.86, .95, .025, .8), (1.86, .95, .02, .6))); a = p.abs(); out = a[:, 1] > .9; e = ((a[:, 0] - 1.97).abs() < .012) & (torch.frac(p[:, 2] / .16 + .5).sub(.5).abs() < .075); e |= ((a[:, 0] - .82).abs() < .004); c[e & out] *= .55; ins = (p.abs() < T(2.05, .95, .95)).all(-1); c[ins] = T(.52, .50, .44); return c
    s.fn(body, bc, (0, 0, 1.0), rad=2.55)
    s.box((0, 0, .06), (2.13, 1.03, .09), BLK, .03)                                   # 아래 검은 고무 띠
    for x in (-1.36, 1.36):
        s.box((x, -1.0, 1.28), (.46, .035, .42), BLK, .034); s.box((x, -1.025, 1.28), (.385, .025, .345), GLASS, .024, spec=.45)   # 창문 두 개
        s.box((x, 1.0, 1.28), (.45, .035, .42), BLK, .035)
    s.box((dx, -1.03 - .05 * min(door / .07, 1), .97), (.66, .03, .89), BLK, .03); s.box((dx, -1.055 - .05 * min(door / .07, 1), .97), (.625, .03, .855), lambda p, n: paint(p, 8.1, .86, ((-.5, -.17, .02, .5), (.45, .8, .02, .5))), .025)   # 문
    s.box((dx - .5, -1.10 - .05 * min(door / .07, 1), .95), (.025, .025, .14), STEEL, .01)
    s.box((.68, -1.06, 1.88), (1.36, .035, .03), STEEL, .008)                          # 문 레일
    s.box((0, -1.16, .02), (.6, .13, .02), STEEL, .008)                               # 발 디딤판
    if ring:
        for x in (-RX, RX):
            for y in (-RY, RY): s.box((x, y, 2.015), (.13, .13, .02), RUST, .006); s.tor((x, y, 2.18), .13, .03, STEEL, "y"); s.box((x, y, 2.05), (.07, .05, .04), RUST, .01)
    for x in (-1.7, 1.7):
        for y in (-.72, .72):
            t = b - z; s.cyl((x, y, -.04), .085, .10, RUST); s.cyl((x, y, -t / 2), .045, t / 2, STEEL); s.coil((x, y, (-.12 - t + .07) / 2), .095, .021, (t - .19) / 2, 5, RUST); s.cyl((x, y, -t + .025), .19, .025, STEEL)
    s.at(*x0)
def craft(s, z, spin=True):
    """z = 뼈대 중심 높이. X자 뼈대 + 날개 네 개"""
    x0 = s.off; s.at(x0[0], x0[1], x0[2] + z); s.box((0, 0, 0), (1.0, .55, .22), GRAY, .05); s.box((0, 0, .27), (.6, .38, .07), GRAY, .03)
    for i in (-1, 1):
        for j in (-1, 1):
            a = math.degrees(math.atan2(j * 1.95, i * 2.45)); L = math.hypot(1.95, 2.45); s.box((i * 1.225, j * .975, .04), (L / 2, .09, .11), GRAY, .02, rz=a)
            s.cyl((i * 2.45, j * 1.95, .12), .20, .24, (.20, .21, .22)); s.cyl((i * 2.45, j * 1.95, .42), .06, .08, STEEL); s.rotor((i * 2.45, j * 1.95, .47), 1.75)
        s.box((i * RX, 0, -.14), (.07, 1.0, .06), GRAY, .01)
        for j in (-1, 1): s.cyl((i * RX, j * RY, -.22), .10, .05, STEEL)
    s.at(*x0)
BAR = 2.31      # 객실 바닥에서 고리 윗막대까지
def claw(s, x, y, z, a, pin, lit=(.55, .40, .05), F=1):
    """a = 0 열림..1 잠김(110도 돈다), pin = 0 빠짐..1 박힘. z = 고리 윗막대 높이"""
    s.tor((x, y, z), .098, .033, (.22, .21, .20), "x", (math.radians(-40), math.radians(130)), R(110 * (1 - a), 0, 0), .35)
    for i in (-1, 1): s.box((x + i * .062, y, z + .16), (.014, .075, .19), GRAY, .006); s.cyl((x + i * .08, y, z + .27), .028, .012, STEEL, "x")
    s.box((x, y, z + .40), (.10, .10, .06), GRAY, .012); s.cyl((x, y, z + .49), .045, .04, STEEL)
    px = x + F * (-.30 + .16 * pin); s.cyl((px, y - .045, z + .088), .022, .15, (.42, .41, .39), "x", spec=.5); s.cyl((px - F * .16, y - .045, z + .088), .036, .02, lit, "x")
    s.box((x - F * .16, y - .045, z + .15), (.09, .05, .025), GRAY, .006); s.box((x - F * .10, y - .045, z + .115), (.012, .05, .06), GRAY, .004)
def claws(s, z, a, pin, F=1):
    for x in (-RX, RX):
        for y in (-RY, RY): claw(s, x, y, z, a, pin, F=F)
def cables(s, z0, z1, slack=0):
    for x in (-RX, RX):
        for y in (-RY, RY):
            if True:                                       # 늘어진 정도와 상관없이 늘 여덟 마디
                pts = [(x + slack * math.sin(math.pi * k / 8) * (1 if x > 0 else -1), y, z0 + (z1 - z0) * k / 8) for k in range(9)]
                for a, b in zip(pts, pts[1:]): s.cap(a, b, .016, STEEL)
def ground(s, col): s.fn(lambda p: p[..., 2], col)
def street(s):
    def g(p, n):
        c = T(.15, .152, .155) * (.72 + .5 * noi(p, .9, 5) + .22 * (noi(p, 38, 2) - .5))[:, None]; x, y = p[:, 0], p[:, 1]
        for xl in (-3.6, 3.6): c[((x - xl).abs() < .06) & (y > -2.4) & (y < 2.2)] = T(.62, .62, .60)
        c[y > 2.35] = T(.42, .41, .39); c[y > 5.2] = T(.22, .28, .13); return c
    s.fn(lambda p: p[..., 2] - .13 * ((p[..., 1] - 2.3) * 8).clamp(0, 1), g)
    for k, (x, w) in enumerate(((-8.5, 4.2), (1.0, 4.2), (10.5, 4.2))):
        BR = (.36, .15, .10); s.box((x, 13, 2.6), (w, 3.5, 2.6), BR, .02)
        def roof(p, w=w): q = p.abs(); return .75 * torch.maximum(torch.maximum(q[..., 1] * .62 + p[..., 2] - 2.4, -p[..., 2]), q[..., 0] - w - .2)
        s.fn(roof, (.22, .13, .10), (x, 13, 5.2)); s.box((x + 2.6, 13.6, 7.4), (.35, .35, 1.0), BR, .02)
        for i in (-2.5, 2.3):
            for zz in (1.6, 4.0): s.box((x + i, 9.5, zz), (.75, .06, .6), (.75, .75, .73), .01); s.box((x + i, 9.45, zz), (.66, .05, .52), GLASS, .01)
        s.box((x - .1, 9.5, 1.15), (.5, .06, 1.05), (.12, .16, .14), .01)
# 비행기: 옆구리 아래가 객실 크기로 비어 있다. 머리는 +x
FB = 2.45      # 배 밑면 높이
def plane(s):
    PW = (.62, .63, .62); H2 = 1.95
    def fus(p):
        x = p[..., 0]; k = ((x - 3.4) / 3.0).clamp(0, 1); tl = ((-x - 5.5) / 7.5).clamp(0, 1); sc = 1 - .62 * k ** 2 - .72 * tl; zc = -.55 * k ** 2 + 1.1 * tl
        q = torch.stack([p[..., 1].abs() - (1.32 * sc - .85 * sc), (p[..., 2] - zc).abs() - (H2 * sc - .85 * sc)], -1); d = ln(q.clamp(min=0)) + q.amax(-1).clamp(max=0) - .85 * sc
        d = torch.maximum(d * .8, torch.maximum(x - 6.4, -13 - x)); q = (p - T(0, 0, -H2 + 1.2)).abs() - T(2.24, 3, 1.38); bay = ln(q.clamp(min=0)) + q.amax(-1).clamp(max=0) - .05
        return torch.maximum(d, -bay)
    def fc(p, n):
        c = T(*PW).expand(len(p), 3).clone() * (.84 + .3 * noi(p + 5, .9, 5))[:, None]; v = noi(p * T(7, 7, .6) + 2, 1, 3); c = c * (1 - .2 * ((v - .45) * 5).clamp(0, 1))[:, None]
        x, y, z = p.T; c[z < -.75] *= .72; w = (z > .45) & (z < .95) & (n[:, 1].abs() > .5)
        for a in (-9, -7.6, -6.2, -4.8, -3.4, -2., -.6, .8, 2.2, 3.4): c[w & ((x - a).abs() < .19)] = T(.05, .06, .07)
        c[(z > .15) & (z < .78) & (x > 4.55) & (x < 5.75) & (((x - 4.55) / .4) % 1 > .08)] = T(.04, .05, .06)
        for a in (-11, -8.3, -5.5, -2.75, 2.75, 4.2): c[(x - a).abs() < .008] *= .5
        ins = (x.abs() < 2.26) & (z < .72) & (y.abs() < 1.25) & (n[:, 1].abs() < .5); c[ins] = T(.20, .215, .20); return c
    s.at(0, 0, FB + H2); s.fn(fus, fc, spec=.12)
    for x in (-2.29, 2.29): s.box((x, -1.27, -H2 + 1.25), (.045, .07, 1.28), BLK, .02)         # 틈을 막는 고무
    s.box((0, -1.27, .70), (2.33, .07, .045), BLK, .02)
    s.box((-1.2, -8, H2 + .02), (1.6, 8.2, .17), PW, .15); s.box((-1.2, 8, H2 + .02), (1.6, 8.2, .17), PW, .15)
    s.box((-11.4, 0, 3.0), (1.1, .12, 2.2), PW, .1, ry=-14)
    s.at()
    for x, r in ((-3.35, .62), (4.55, .42)):
        for y in ((-.95, .95) if x < 0 else (-.22, .22)): s.cyl((x, y, r), r, .17 if x < 0 else .11, (.05, .05, .05), "y", .06); s.cyl((x, y - .1, r), r * .5, .09, (.45, .45, .44), "y")
        s.cyl((x, 0, r + 1.3), .11, 1.3, STEEL); s.cyl((x, 0, r), .07, .9 if x < 0 else .3, STEEL, "y")
        if x < 0: s.box((x, 0, r + .75), (.12, .85, .09), STEEL, .02)
def man(s, x, y, rz=0):
    """크기를 보여 주는 정비사 자리"""
    O1 = (.50, .19, .05)
    for i in (-1, 1): s.cap((x + i * .10, y, .06), (x + i * .09, y, .88), .085, O1); s.cap((x + i * .22, y, 1.40), (x + i * .27, y - .05, .92), .055, O1); s.box((x + i * .10, y - .04, .05), (.05, .13, .05), BLK, .02)
    s.cap((x, y, .98), (x, y, 1.36), .17, O1); s.cap((x, y, 1.58), (x, y, 1.68), .10, (.45, .32, .25)); s.cap((x, y, 1.66), (x, y, 1.72), .115, (.12, .12, .13))
def lift(s, zt):
    """유압 받침. zt = 윗판의 윗면 높이"""
    YE = (.50, .36, .06); s.box((0, 0, .12), (1.35, .62, .10), YE, .02)
    for x in (-1.2, 1.2):
        for y in (-.62, .62): s.cyl((x, y, .11), .11, .06, BLK, "y")
    for x in (-.8, .8): s.cyl((x, 0, .24), .17, .10, YE); s.cyl((x, 0, (.2 + zt) / 2), .10, (zt - .2) / 2, (.62, .62, .62), spec=.6); s.cyl((x, 0, zt * .28 + .16), .135, max(zt * .28 - .1, .02), (.50, .50, .50), spec=.5)
    s.box((0, 0, zt - .05), (1.35, .55, .05), YE, .015)
def apron(s):
    def g(p, n):
        c = T(.34, .335, .32) * (.72 + .5 * noi(p, .6, 5) + .12 * (noi(p, 30, 2) - .5))[:, None]; x, y = p[:, 0], p[:, 1]
        c[((torch.frac(x / 5 + .3)).sub(.5).abs() < .004) | ((torch.frac(y / 5 + .2)).sub(.5).abs() < .004)] *= .4; c[(y + x * .05 + 2.3).abs() < .06] = T(.50, .40, .10); q = y > 16; c[q] = (T(.20, .25, .12) * (.7 + .6 * noi(p, .8, 4))[:, None])[q]; return c
    s.fn(lambda p: p[..., 2], g)
    for x, w, h in ((-34, 9, 3), (-14, 7, 2.2), (30, 12, 3.4)): s.box((x, 85, h), (w, 5, h), (.42, .43, .42), .05)
def trees(s):
    for k in range(26): s.fn(lambda p, r=3 + 1.6 * math.sin(k * 7.1): ln(p * T(.75, 1, 1)) - r, (.13, .17, .10), (-70 + k * 5.8, 100 + 5 * math.sin(k * 3.3), 1))
# ── 컷 (자세만 받는 함수 + 카메라)
def woman(s, x, y, z=0, face=0, bag=None, bare=False):
    """여행자 자리(올리브색 재킷, 청바지, 묶은 머리). face = 바라보는 방향(도, 0이면 -y)"""
    OL, JE, SK, HA = (.27, .28, .19), (.17, .23, .33), (.62, .45, .36), (.03, .028, .028); a = math.radians(face); q = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
    for i in (-1, 1):
        s.cap((*q(i * .09, 0), z + .10), (*q(i * .085, 0), z + .82), .075, JE); s.cap((*q(i * .09, .03), z + .04), (*q(i * .09, -.13), z + .04), .04, SK if bare else (.7, .7, .68))
        s.cap((*q(i * .20, 0), z + 1.33), (*q(i * .25, -.03), z + .85), .055, OL); s.cap((*q(i * .25, -.03), z + .80), (*q(i * .25, -.04), z + .76), .04, SK)
    s.cap((*q(0, 0), z + .90), (*q(0, 0), z + 1.28), .165, OL); s.cap((*q(0, 0), z + 1.42), (*q(0, -.01), z + 1.52), .085, SK); s.cap((*q(0, .035), z + 1.50), (*q(0, .03), z + 1.56), .10, HA); s.cap((*q(0, .13), z + 1.46), (*q(0, .15), z + 1.30), .035, HA)
    if bag: s.box((*q(*bag), z + .33), (.21, .13, .29), (.22, .03, .04), .04, rz=face); s.box((*q(*bag), z + .75), (.11, .012, .18), STEEL, .006, rz=face)
def beach(s):
    def g(p, n):
        x = p[:, 0]; c = T(.60, .53, .41) * (.78 + .30 * noi(p, .7, 5) + .14 * noi(p, 9, 3))[:, None]; w = ((x - 7.4 + .8 * noi(p, .25, 2)) * 1.2).clamp(0, 1)[:, None]; c = c * (1 - .42 * w)
        sea = x > 9.2 + .9 * noi(p * T(1, 1, 0), .22, 3); c[sea] = (T(.16, .30, .31) * (.8 + .5 * noi(p * T(1.6, .25, 0), .7, 4))[:, None])[sea]; fo = sea & (noi(p * T(1.1, .16, 0) + 3, .8, 4) > .56); c[fo] = T(.72, .75, .74); return c
    s.fn(lambda p: .8 * (p[..., 2] - .05 * torch.sin(p[..., 0] * 2.1 + torch.sin(p[..., 1] * 1.3)) * torch.sin(p[..., 1] * 1.7) * (8 - p[..., 0]).clamp(0, 2) / 2 + .10 * (p[..., 0] - 6).clamp(0, 4)), g)
CAM = {"3": dict(eye=(-1.7, -5.3, 1.55), look=(.12, -1, 1.62), hfov=47), "8": dict(eye=(-5.4, -4.7, 1.6), look=(1.6, -1.75, 1.72), hfov=50), "2": dict(eye=(-4.6, -11.2, 1.65), look=(.1, 0, 3.15), hfov=43), "4a": dict(eye=(-2.62, -1.95, 3.12), look=(-1.35, -.25, 2.86), hfov=52),
       "4b": dict(eye=(-4.4, -3.6, .42), look=(-.75, -.2, 1.02), hfov=48), "6a": dict(eye=(-4.2, -12.0, 1.6), look=(.75, 0, 2.95), hfov=50), "6b": dict(eye=(-.60, -2.05, FB + 2.46), look=(-1.72, -.75, FB + 2.27), hfov=42)}
def P2(z, sq, slack=0, h=1.5):
    s = S(); s.bg = True; street(s); s.bg = False; cabin(s, z, sq); b = z + .5 - sq; claws(s, b + BAR, 1, 1); t = b + BAR + .52; craft(s, t + h); cables(s, t, t + h - .25, slack); return s
def P4(a=1, pin=1, z=0, sq=.03, slack=0, h=1.5): 
    s = S(); s.bg = True; street(s); s.bg = False; cabin(s, z, sq); b = z + .5 - sq; claws(s, b + BAR, a, pin); t = b + BAR + .52; craft(s, t + h - slack * .3); cables(s, t, t + h - .25 - slack * .3, slack); return s
def P6(up, a=0, pin=0, sq=0):
    """up = 객실 바닥이 올라간 높이. 다 올라가면 FB-.5+.02"""
    s = S(); s.bg = True; apron(s); trees(s); plane(s); man(s, 3.25, -2.6); s.bg = False; cabin(s, up, sq); lift(s, up + .5 - sq - .03); claws(s, FB + .02 + BAR, a, pin, -1); return s
def P3(door=1, w=None, a=1):
    s = S(); s.bg = True; street(s); s.bg = False; cabin(s, 0, .03, door); b = .47; claws(s, b + BAR, a, a); t = b + BAR + .52; craft(s, t + 1.476); cables(s, t, t + 1.226, .08)
    s.box((1.5, .55, b + .55), (.35, .3, .45), (.10, .19, .15), .08); s.box((1.5, .9, b + 1.0), (.35, .08, .5), (.10, .19, .15), .06)
    if w: woman(s, *w[:4], bag=w[4])
    return s
def P8(door=1, w=(1.6, -2.4, 0, 100)):
    s = S(); s.bg = True; beach(s); s.bg = False; cabin(s, -.07, .03, door); b = .40; claws(s, b + BAR, 1, 1); t = b + BAR + .52; craft(s, t + 1.476); cables(s, t, t + 1.226, .08)
    s.box((1.5, .55, b + .55), (.35, .3, .45), (.10, .19, .15), .08); s.box((1.5, .9, b + 1.0), (.35, .08, .5), (.10, .19, .15), .06)
    if w: woman(s, *w[:4], bare=True)
    return s
UP = FB - .48
def shot(k, s, out, **kw): return render(s, f"{O}/{out}.png", **{**CAM[k], **kw})
def bgonly(q): r = S(); r.o = [o for o in q.o if o[6]]; return r
def tex():
    s = S(); cabin(s); sk = ((.62, .62, .62),) * 2
    render(s, f"{O}/tex_front.png", (0, -20, 1.4), (0, 0, 1.4), w=1536, h=928, ortho=4.8, sky=sk, ss=2, sun=(-.2, -.6, .8), haze=0)
    render(s, f"{O}/tex_end.png", (-20, 0, 1.4), (0, 0, 1.4), w=960, h=1072, ortho=2.6, sky=sk, ss=2, sun=(-.6, -.2, .8), haze=0)
    render(s, f"{O}/tex_roof.png", (0, -.01, 20), (0, 0, 0), w=1536, h=832, ortho=4.8, sky=sk, ss=2, sun=(-.2, -.2, .9), haze=0)
if __name__ == "__main__": exec(sys.argv[1])

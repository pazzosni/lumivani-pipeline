# -*- coding: utf-8 -*-
"""v1의 장면.py(크기·자세)를 그대로 읽어 Blender Cycles용 진짜 입체로 만든다. 움직임 시간은 v1과 같다.
틀.py 대신 기록만 하는 S를 끼워 넣어, 자세 함수(P2, P3, P4, P6, P8)가 내놓는 부품 목록을 받는다."""
import sys, os, math, types
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
def T(*a): return np.array(a, float)
def Rm(rx, ry, rz):
    a, b, c = [math.radians(v) for v in (rx, ry, rz)]
    X = np.array(((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a)))); Y = np.array(((math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b))))
    Z = np.array(((math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1))); return Z @ Y @ X
I3 = np.eye(3)
class S:
    """부품 = (종류, 치수, 색, 자리, 회전, 배경인지, 꼬리표)"""
    def __init__(s): s.o = []; s.disc = []; s.off = (0, 0, 0); s.bg = False; s.tag = ""
    def at(s, x=0, y=0, z=0): s.off = (x, y, z); return s
    def put(s, k, dim, col, c, m=None): s.o.append((k, tuple(dim), col, T(*[a + b for a, b in zip(c, s.off)]), I3 if m is None else m, s.bg, s.tag))
    def box(s, c, h, col, r=.01, rz=0, ry=0, rx=0, spec=.1): s.put("box", (*h, r), col, c, Rm(rx, ry, rz))
    def cyl(s, c, r, h, col, ax="z", b=.005, spec=.2): s.put("cyl", (r, h, b), col, c, {"x": Rm(0, 90, 0), "y": Rm(-90, 0, 0), "z": None}[ax])
    def cap(s, a, b, r, col, spec=.2): s.put("cap", (r,), col, a); s.o[-1] = (*s.o[-1], T(*b) - T(*a))
    def tor(s, c, R0, r, col, ax="y", arc=None, m=None, spec=.3): s.put("tor" + ax, (R0, r, *(arc or (0, math.pi))), col, c, m)
    def coil(s, c, R0, r, h, n, col): s.put("coil", (R0, r, n), col, c); s.o[-1] = (*s.o[-1], h)
    def fn(s, f, col, c=(0, 0, 0), spec=.1, rad=1e6): s.put("fn", (), "fn", c)
    def rotor(s, c, r, tilt=0): s.disc.append(([a + b for a, b in zip(c, s.off)], r))
stub = types.ModuleType("틀"); stub.__dict__.update(S=S, T=T, R=Rm, G=None, math=math, np=np, torch=types.SimpleNamespace(), ln=None, GM=.68, render=None, Image=None)
sys.modules["틀"] = stub; sys.path.insert(0, os.path.join(ROOT, "코드")); import 장면 as J
for k in ("street", "apron", "trees", "beach"): setattr(J, k, lambda s: None)
WHITE, STEEL, RUST, BLK, GRAY, GLASS = J.WHITE, J.STEEL, J.RUST, J.BLK, J.GRAY, J.GLASS
def cabin(s, z=0, sq=0, door=0, ring=True, dark_in=False):
    """v1과 크기·자리가 같다. 몸통·창·대갈못은 'body' 한 덩어리로 자세히 만든다"""
    b = z + .50 - sq; x0 = s.off; s.at(x0[0], x0[1], x0[2] + b); s.tag = "cabin"
    s.put("body", (), WHITE, (0, 0, 0)); k = min(door / .07, 1); s.put("door", (), WHITE, (1.34 * door, -.05 * k, 0))
    if ring:
        for x in (-J.RX, J.RX):
            for y in (-J.RY, J.RY): s.box((x, y, 2.015), (.13, .13, .02), RUST, .006); s.tor((x, y, 2.18), .13, .03, STEEL, "y"); s.box((x, y, 2.05), (.07, .05, .04), RUST, .01)
    for x in (-1.7, 1.7):
        for y in (-.72, .72):
            t = b - z; s.cyl((x, y, -.04), .085, .10, RUST); s.cyl((x, y, -t / 2), .045, .25, STEEL); s.coil((x, y, (-.12 - t + .07) / 2), .095, .021, (t - .19) / 2, 5, RUST); s.cyl((x, y, -t + .025), .19, .025, STEEL)
    s.at(*x0); s.tag = ""
J.cabin = cabin; _craft, _claw = J.craft, J.claw
def craft(s, z, spin=True): s.tag = "craft"; _craft(s, z); s.put("craftx", (), GRAY, (0, 0, z)); s.tag = ""
def claw(s, *a, **k): s.tag = "claw"; _claw(s, *a, **k); s.tag = ""
J.craft, J.claw = craft, claw
def plane(s): s.tag = "plane"; s.put("plane", (), WHITE, (0, 0, 0)); s.tag = ""
J.plane = plane; J.man = lambda *a, **k: None
def ss(t, a, b): x = min(max((t - a) / (b - a), 0), 1); return x * x * x * (x * (6 * x - 15) + 10)
UP = J.UP
def door3(t): x = min(max((t - 3) / 41, 0), 1); return max(1 - (x * x * (3 - 2 * x)), 1e-4)
POSE = {   # v1 움직임.py와 같은 시간표
    "4a": lambda t: J.P4(ss(t, 6, 40), ss(t, 43, 54), 0, .03, .08 * (1 - ss(t, 56, 76))),
    "4b": lambda t: J.P4(1, 1, .62 * (1 - math.cos(math.pi / 2 * min(max((t - 22) / 66, 0), 1))), .05 - .12 * ss(t, 4, 30)),
    "2": lambda t: J.P2(.95 * (1 - ss(t, -22, 46)), -.05 + .11 * ss(t, 40, 52) - .05 * ss(t, 52, 62) + .02 * ss(t, 62, 72)),
    "3a": lambda t: J.P3(1, None, 0), "3b": lambda t: J.P3(door3(t), None, 0),
    "6a": lambda t: J.P6(UP * ss(t, 0, 80)), "6b": lambda t: J.P6(UP - .3 * (1 - ss(t, -14, 26)), ss(t, 28, 56), ss(t, 59, 70)), "8": lambda t: J.P8(1, None)}
CAM = {k: dict(v) for k, v in J.CAM.items()}; CAM["3a"] = CAM["3b"] = CAM["3"]
CAM["2"] = dict(eye=(-3.6, -8.6, 1.35), look=(.1, 0, 2.55), hfov=43)       # v2: 물건이 더 크게 차도록 가깝게
CAM["6a"] = dict(eye=(-3.3, -9.3, 1.5), look=(.45, 0, 2.55), hfov=50)
FB = J.FB

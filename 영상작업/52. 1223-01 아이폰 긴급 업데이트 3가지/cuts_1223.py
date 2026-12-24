# -*- coding: utf-8 -*-
"""1223-01 컷표. at = 시작(초 | (대사 번호, 더할 초) | (대사 번호, "split")), file = 후보v2 클립, in = 클립에서 쓰기 시작하는 초"""
BURST = 29 / 30             # 유리가 터지는 순간(손이 카메라로 덮침)
TUGS = [.10, .40]           # 해커가 목도리를 당기는 순간
DRAGS = [1.84, 2.2, 2.55]    # 바닥에서 홱 끌려가는 순간
# 훅 컷: z = 확대(처음, 끝), dy = 그림을 내리는 양(px, 위쪽은 속보 띠가 가림), c = 확대 중심, sp = 재생 속도, jerk = 홱홱 끌려가게 감을 클립 프레임 수, punch = 컷 시작 때 확 당겨지는 양
CUTS = [
 dict(id="h1", at=0, file="k1b1_01", img="k1b", z=(1.12, 1.22), dy=25, c=(.62, .52), punch=.0, sp=1.6),
 dict(id="h2", at=.6, file="k2v1_01", img="k2", z=(1.0, 1.06), dy=155, c=(.5, .17), punch=.10),
 dict(id="h3", at=29 / 30, file="k3v1_01", img="k3", z=(1.0, 1.02), dy=170, c=(.5, .45), punch=.24),
 dict(id="h4", at=1.8, file="k4b1_01", img="k4", jerk=19, z=(1.30, 1.06), dy=-10, c=(.42, .62), punch=.10),
 dict(id="n1", at=3.0, file="n1_02", img="n1"),
 dict(id="n1b", at=(2, "split"), file="n1b_02", img="n1", z=(1.12, 1.16)),
 dict(id="n2", at=(3, 0), file="n2_01", img="n2"),
 dict(id="n2b", at=(4, 0), file="n2b_01", img="n2", z=(1.12, 1.16)),
 dict(id="t1", at=(5, 0), file="t1_01", img="t1"),
 dict(id="t1p", at=(5, 1.65), file="t1_01", img="t1", **{"in": 1.95}, z=(1.18, 1.21)),        # 반쯤 감긴 28~29번 프레임을 건너뜀
 dict(id="t1b", at=(6, 0), file="t1b_02", img="t1", z=(1.12, 1.16)),
 dict(id="t2", at=(7, 0), file="t2_06", img="t2"),
 dict(id="t2b", at=(8, 0), file="t2b_01", img="t2", z=(1.12, 1.16)),
 dict(id="t3", at=(9, 0), file="t3_02", img="t3"),
 dict(id="t3b", at=(11, 0), file="t3b_01", img="t3", z=(1.12, 1.16)),
 dict(id="m1", at=(12, 0), file="m1_01", img="m1"),
 dict(id="cta", at=(13, 0), file="cta_02", img="cta"),
 dict(id="ctb", at=(14, 0), file="ctb_01", img="cta", z=(1.10, 1.14)),
]
ICONS = [(5, "gear273", .75, 540, 1060, .62), (7, "autosw", .5, 212, 520, .54), (9, "hackpop", .55, 290, 400, .6)]
FOLEY = [("n1", 1.22, "tap"), ("n1", 1.6, "tap"), ("n1", 1.97, "tap"), ("n1b", .75, "tap"), ("n2", 1.1, "tap"), ("t1", .62, "tap"), ("t1", 1.0, "tap"), ("t1", 1.4, "tap"), ("t1b", .3, "tap"), ("t2", .06, "tap"), ("t2", .31, "tap"), ("t2", .43, "tap"), ("t2", .75, "tap"), ("t2", 1.06, "tap"), ("t2", 1.5, "tap"), ("t2", 1.81, "tap"), ("t3b", .68, "tap"), ("m1", .5, "tap"), ("m1", .85, "tap"), ("m1", 1.15, "tap"), ("m1", 1.5, "tap"), ("m1", 1.9, "tap")]

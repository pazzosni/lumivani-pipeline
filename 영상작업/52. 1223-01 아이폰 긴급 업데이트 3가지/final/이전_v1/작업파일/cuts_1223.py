# -*- coding: utf-8 -*-
"""1223-01 컷표. at = 시작(초 | (대사 번호, 더할 초) | (대사 번호, "split")), file = 후보v2 클립, in = 클립에서 쓰기 시작하는 초"""
BURST = 1.0                 # 유리가 터지는 순간
HITS = [.12, .55]           # 검은 손이 유리를 치는 순간
TUGS = [2.07, 2.42, 2.74]    # 목도리를 당기는 순간
SHARD_AT = (760, 820)       # 파편이 퍼지는 가운데
FACE_ = (330, 800, 250)     # 훅 두 번째 컷의 루미 얼굴(x, y, 반지름)
CUTS = [
 dict(id="hA", at=0, file="hA2_01", img="h1", z=(1.0, 1.06), punch=0),
 dict(id="hB", at=.9375, file="hB2_01", img="h2", **{"in": 0}, z=(1.0, 1.05), punch=.03),
 dict(id="hC", at=2.0, file="hC_01", img="h3", **{"in": .0625}, z=(1.0, 1.05), punch=.06),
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

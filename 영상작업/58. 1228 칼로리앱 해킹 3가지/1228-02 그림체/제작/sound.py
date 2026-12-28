# -*- coding: utf-8 -*-
"""그림체판 소리 + 합치기: run.py sound.py (render.py make 다음에)"""
import os, sys, json
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); from mixer import *
T = json.load(open(os.path.join(H_, "timeline.json"), encoding="utf-8")); L = T["lines"]; TOTAL = T["total"]; c = lambda i, k: L[i]["caps"][k][1]; st = lambda i: round((L[i]["start"] - .08) * 30) / 30
s = Snd(TOTAL)
s.add(0, s.boom(), .22); s.add(.1, s.riser(.7), .10); s.add(.55, s.swish(.26), .20); s.add(.8, s.boom(), .34); s.add(.8, s.clack(), .16)
for i in range(1, 11): s.add(st(i), s.swish(.3), .15)
s.add(c(1, 2), s.swish(.3), .13); s.add(c(1, 2) + .02, s.pop(.8), .16)
for k in range(18): s.add(c(2, 0) + k * .07, s.tick(1500 + k * 45), .05)
s.add(c(2, 0) + 1.26, s.boom(), .22)
for k, q in enumerate((c(3, 1), c(3, 2), c(3, 3), c(3, 4) + .05)): s.add(q - .08, s.pop(1 + k * .12), .20)
s.add(c(4, 0) + .35, s.good(), .10); s.add(c(4, 1) + .35, s.good(), .10); s.add(c(4, 2) + .12, s.clack(), .18)
s.add(c(5, 1), s.swish(.7), .07); s.add(c(5, 2) + .05, s.pop(), .15)
s.add(c(6, 0), s.ding(), .08); s.add(c(6, 1), s.buzz(), .10)
s.add(c(7, 0), s.ding(), .08); s.add(c(7, 1) + .38, s.clack(), .13); s.add(c(7, 2) + .12, s.good(), .10)
s.add(c(8, 0), s.ding(), .08); s.add(c(8, 1), s.pop(), .14); s.add(c(8, 2) - .05, s.pop(1.2), .14); s.add(c(8, 3) - .05, s.buzz(), .10)
for k in range(7): s.add(c(9, 1) + k * .13, s.coin(), .05)
for k in range(3): s.add(c(9, 2) + k * .12, s.pop(1 + k * .1), .13)
for k in range(4): s.add(c(10, 0) + .15 + k * .22, s.swish(.22), .07)
s.add(c(10, 2) - .05, s.good(), .13)
F = os.path.join(H_, "..", "final"); finish(H_, T, TOTAL, s.o, r"H:\LUMIVANI\영상작업\mixkit-a-very-happy-christmas-897.mp3", st(1), os.path.join(H_, "_build", "v.mp4"), os.path.abspath(os.path.join(F, "1228-02_final_v2.mp4")), os.path.abspath(os.path.join(H_, "..", "final", "1228-02_mobile_v2.mp4")))

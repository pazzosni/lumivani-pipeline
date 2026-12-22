# -*- coding: utf-8 -*-
"""1222-02 v2 컷표 — 전부 1.0배 재생(sp=1). in=원본에서 쓰기 시작하는 초(프레임/16), dur=길이(초). 팝업 좌표는 1080x1920"""
import sfx as S
V="후보영상_v2/"; F=1/16
CUTS=[dict(id="1",file=V+"w1_01.mp4",**{"in":1*F},dur=1.07,punch=.03,z1=1.03),
 dict(id="2",file=V+"w2_01.mp4",**{"in":2*F},dur=1.0,z0=1.02,z1=1.06),
 dict(id="3",file=V+"w3_02.mp4",**{"in":2*F},dur=1.07,shake=[.38]),
 dict(id="4",file=V+"w4_02.mp4",**{"in":1*F},dur=.87),
 dict(id="5",file=V+"x5_01.mp4",**{"in":1*F},dur=.8,z0=1.0,z1=1.14,c=(.5,.4)),
 dict(id="6",file=V+"w6_01.mp4",**{"in":0.0},dur=1.1,punch=.22,shake=[.02],c=(.45,.4)),
 dict(id="7",file=V+"x7_01.mp4",**{"in":2*F},dur=.83),
 dict(id="8",file=V+"w8_01.mp4",**{"in":0.0},dur=1.2,shake=[0.02],z1=1.08,c=(.55,.4)),
 dict(id="9",file=V+"w9_03.mp4",**{"in":3*F},dur=1.1,z1=1.05,c=(.45,.35))]
def P(cut,at,ln,im,x,y,k=1.,**q): return dict(cut=cut,at=at,len=ln,im=im,x=x,y=y,k=k,**q)
FX=[P("1",.38,.69,"heart",250,560,.8),P("1",.5,.57,"heart",440,470,1.1),P("1",.64,.43,"heart",150,700,.6),
 P("2",.1,.4,"star",880,420,1.3),P("2",.34,.4,"star",190,900,.9),P("2",.56,.42,"star",920,1010,1.1),
 P("3",.38,.68,"bonk",275,255,.95),
 P("9",.32,.8,"respect",540,1500,1.,hold=1)]
SOUNDS=[("1",.36,S.heart(.32)),
 ("2",.05,S.shimmer(.3,.95)),
 ("3",.12,S.whoosh(.3,.24)),("3",.38,S.bonk(.75)),
 ("4",.22,S.slide(.2,.32)),
 ("5",0,S.stop(.45)),("5",.25,S.crickets(.07,.55)),
 ("6",0,S.cone_pop(.8)),("6",.28,S.ding(.12,1320)),
 ("7",.18,S.creak(.17,.5)),
 ("8",0,S.boom(.9,1.2)),("8",.32,S.creak(.07,.55)),
 ("9",.1,S.creak(.07,.55)),("9",.32,S.boom(.65,.85)),("9",.32,S.stringer(.2,.85))]
BGM_DB,BGM_SS=-23,0

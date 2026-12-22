# -*- coding: utf-8 -*-
"""1222-02 컷표 — in=원본에서 쓰기 시작하는 초, dur=영상 길이(초), sp=재생 배율. 팝업 좌표는 1080x1920"""
import sfx as S
V="후보영상/"
CUTS=[dict(id="1",file=V+"v1_01.mp4",**{"in":.9},dur=1.8,sp=1.12,punch=.03,z1=1.03),
 dict(id="2",file=V+"v2_01.mp4",**{"in":.2},dur=1.5,sp=1.6,z0=1.02,z1=1.08),
 dict(id="3",file=V+"v3_01.mp4",**{"in":.5},dur=2.0,sp=1.2,shake=[.92]),
 dict(id="4",file=V+"v4_01.mp4",**{"in":1.25},dur=1.2,sp=1.3),
 dict(id="5",file=V+"v5_01.mp4",**{"in":2.46},dur=1.3,sp=.33,z0=1.0,z1=1.16,c=(.5,.4)),
 dict(id="6",file=V+"v6_01.mp4",**{"in":0.0},sp=.76,dur=1.8,punch=.22,shake=[.02],c=(.45,.4)),
 dict(id="7",file=V+"v7_01.mp4",**{"in":.25},dur=1.5,sp=.9),
 dict(id="8",file=V+"v8_01.mp4",**{"in":.05},dur=2.0,sp=1.3,shake=[0.02],z1=1.08,c=(.55,.4)),
 dict(id="9",file=V+"v9_01.mp4",**{"in":.3},dur=1.7,sp=1.4,z1=1.06,c=(.45,.35))]
def P(cut,at,ln,im,x,y,k=1.,**q): return dict(cut=cut,at=at,len=ln,im=im,x=x,y=y,k=k,**q)
FX=[P("1",.35,1.35,"heart",250,560,.8),P("1",.6,1.15,"heart",440,470,1.1),P("1",.95,.85,"heart",150,700,.6),
 P("2",.15,.55,"star",880,420,1.3),P("2",.45,.55,"star",190,900,.9),P("2",.75,.6,"star",920,1010,1.1),
 P("3",.92,.8,"bonk",275,255,.95),
 P("9",.75,.95,"respect",540,1500,1.,hold=1)]
SOUNDS=[("1",.32,S.heart(.32)),
 ("2",0,S.shimmer(.3)),("2",.86,S.shimmer(.16,1.0)),
 ("3",.6,S.whoosh(.3,.32)),("3",.92,S.bonk(.75)),
 ("4",.4,S.slide(.2,.6)),
 ("5",0,S.stop(.45)),("5",.35,S.crickets(.07,.95)),
 ("6",0,S.cone_pop(.8)),("6",.28,S.ding(.12,1320)),
 ("7",.1,S.creak(.17,1.2)),
 ("8",0,S.boom(.9)),("8",.75,S.creak(.07,.6)),
 ("9",.35,S.creak(.07,.6)),("9",.75,S.boom(.65,.95)),("9",.75,S.stringer(.2,.95))]
BGM_DB,BGM_SS=-23,0    # BGM: 5번 summers-here, 0초~5번 컷 시작까지만(뚝 끊김)

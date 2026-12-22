# -*- coding: utf-8 -*-
"""1222-02 v3 컷표 — v2의 9컷은 그대로(cuts_v2.py), 새 장면 A~H 추가. 전부 1.0배 재생. 순서 1234 ABCDEF 56789 GH"""
import cuts_v2 as O, sfx_v3 as S
from cuts_v2 import P
V="후보영상_v2/"; F=1/16
def N(i,f,k,d,**q): return dict(id=i,file=V+f+".mp4",**{"in":k*F},dur=d,**q)
NEW1=[N("A","yA_03",1,1.45,z1=1.04,c=(.4,.45)),
 N("B","yB_03",2,1.4,z0=1.0,z1=1.08,c=(.55,.33)),
 N("C","yC_01",0,1.5,shake=[.25],z1=1.06,c=(.55,.33)),
 N("D","yD_03",0,1.03,shake=[.5]),
 N("E","yE_01",2,1.63,z1=1.03),
 N("F","yF_01",1,1.43,z1=1.08,c=(.45,.45))]
NEW2=[N("G","yG_03",2,1.4,shake=[.75]),
 N("H","yH_02",0,1.27,z0=1.0,z1=1.1,c=(.5,.4))]
CUTS=O.CUTS[:4]+NEW1+O.CUTS[4:]+NEW2
FX=O.FX+[P("B",.3,.8,"heart",270,520,.8),P("B",.45,.85,"heart",860,430,1.1),P("B",.62,.7,"heart",180,820,.6),
 P("C",.8,.66,"anger",830,420,.9),
 P("D",.54,.47,"sweat",890,560,1.),
 P("G",.75,.4,"star",540,800,1.7),P("G",.8,.36,"star",380,680,.9),P("G",.84,.36,"star",700,690,1.)]
SOUNDS=O.SOUNDS+[("A",.36,S.flick(.4)),
 ("B",.02,S.shimmer(.26,.9)),("B",.3,S.heart(.32)),
 ("C",.08,S.whoosh(.28,.2)),("C",.25,S.tak(.7)),
 ("D",.48,S.startle(.36)),
 ("E",.34,S.stretch(.22,.5)),("E",1.05,S.slide(.16,.36)),
 ("F",.25,S.rustle(.34,.95)),
 ("G",.42,S.whoosh(.25,.28)),("G",.75,S.clap(.85)),
 ("H",.25,S.wah(.38,.98))]
BGM_DB,BGM_SS=O.BGM_DB,O.BGM_SS

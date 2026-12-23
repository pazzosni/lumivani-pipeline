# -*- coding: utf-8 -*-
"""1222-02 v4 컷표 — 도로용 콘. 1~4·A~E·5는 v3 그대로, F·6·7·8·9·H 새로, G는 털색만 보정. 전부 1.0배 재생"""
import cuts_v3 as O, sfx_v4 as S
from cuts_v2 import P
V="후보영상_v2/"; F=1/16
def N(i,f,k,d,**q): return dict(id=i,file=V+f+".mp4",**{"in":k*F},dur=d,**q)
D={c["id"]:c for c in O.CUTS}
CUTS=[D[i] for i in "1234ABCDE"]+[
 N("F","zG_01",0,1.2),
 D["5"],
 N("6","z6_02",2,1.4,shake=[.5]),
 N("7","z7_01",4,.8),
 N("8","y8_02",1,1.2,shake=[.02]),
 N("9","z9_01",2,1.17),
 N("G","yG_03c",4,1.23,shake=[.62]),
 N("P","zP_01",2,.93),
 N("Q","zQ_01",3,.87,shake=[.38])]
KEEP=set("1234ABCDE5")
FX=[f for f in O.FX if f["cut"] in KEEP]+[
 P("6",.5,.85,"thunk",560,1480,1.),
 P("9",.45,.71,"respect",540,1500,1.,hold=1),
 P("G",.62,.4,"star",540,800,1.7),P("G",.67,.36,"star",380,680,.9),P("G",.71,.36,"star",700,690,1.),
 P("Q",.38,.49,"tunk",560,1480,1.)]
SOUNDS=[s for s in O.SOUNDS if s[0] in KEEP]+[
 ("F",.15,S.whoosh(.25,.25)),("F",.5,S.scrape(.2,.4)),
 ("6",.24,S.fall(.24,.24)),("6",.5,S.thunk(.95)),("6",1.0,S.ding(.1,1320)),
 ("7",.12,S.scrape(.26,.38)),
 ("8",0,S.boom(.9,1.2)),("8",.22,S.scrape(.16,.42)),
 ("9",.12,S.scrape(.16,.35)),("9",.45,S.boom(.6,.72)),("9",.45,S.stringer(.2,.72)),
 ("G",.3,S.whoosh(.25,.28)),("G",.62,S.clap(.85)),
 ("P",.2,S.scrape(.2,.4)),("P",.55,S.slide(.17,.3)),
 ("Q",.17,S.fall(.24,.2)),("Q",.38,S.thunk(.95))]
BGM_DB,BGM_SS=O.BGM_DB,O.BGM_SS
if __name__=="__main__": print(round(sum(c["dur"] for c in CUTS),2))

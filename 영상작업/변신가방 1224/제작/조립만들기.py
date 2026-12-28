# -*- coding: utf-8 -*-
"""가방 → 차 편의 조립 json을 만든다. python 조립만들기.py  (고른 클립 번호만 바꾸면 된다)"""
import json
def mk(out,x,c1,c3,c4a,c4b,c4z,c5,c2,put="put_mix_01",w=(.4,2.4,1.6),b=(.15,1.3,1.0),z=(.5,2.9,1.35),e=(.2,2.2,1.15),a4=(.0625,.95)):
    V="영상/%s_"%x; f=lambda n:n if "/" in n else V+n+".mp4"; d=(w[1]-w[0])/w[2]
    cuts=[{"f":f(c1),"a":w[0],"b":w[1],"sp":w[2],"s":[["step",t,.6] for t in (.15,.6,1.02) if t<d]},
    {"f":f(put),"a":.35,"b":1.5,"sp":1.15,"s":[["put",.8,1.1]]},
    {"f":f(c2),"a":b[0],"b":b[1],"sp":b[2],"s":[["click",.35,1.2],["servo",.75,.5]]},
    {"f":f(c3),"a":0,"b":1.3,"s":[["servo",0,.9],["clank",.25,1],["clank",.65,.8],["servo",.75,.7]]},
    {"f":f(c4a),"a":a4[0],"b":a4[1],"s":[["servo",0,.9],["clank",.25,1],["clank",.55,.7]]},
    {"f":f(c4b),"a":.0625,"b":.95,"hold":.12,"s":[["servo",0,.8],["clank",.3,.9],["slam",.6,1.2]]},
    {"f":f(c4z),"a":z[0],"b":z[1],"sp":z[2],"s":[["step",.15,.6],["step",.45,.6],["step",.75,.6],["step",1.0,.5],["clank",1.4,.6]]},
    {"f":f(c5),"a":e[0],"b":e[1],"sp":e[2],"s":[["engine",-.0,.7],["away",.35,1]]}]
    json.dump({"out":"final/"+out,"amb":.055,"cuts":cuts},open("조립_%s.json"%out,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
if __name__=="__main__":
    mk("호텔_v1","호","c1_fast_01_색","c3_mix_01","c4a_mix_02","c4b_mix_01","c4z_mix_03","c5_mix_01","c2_mix_01",b=(.15,1.55,1.25))

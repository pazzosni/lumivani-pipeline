"""공항 v2 조립 json. 탑승은 건너뛰는 지점(0.81초)에서 컷을 나누고 뒤쪽은 확대한다."""
import json,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from 조립만들기 import mk
mk("공항_v2","공","c1_fast_02_색","c3_mix_01","c4a_mix_02","c4b_mix_01","c4z_mix_01","c5_mix_01","영상/c2_mix_01.mp4",b=(.12,1.25,1.0))
p="조립_공항_v2.json"; d=json.load(open(p,encoding="utf-8")); c=d["cuts"]; f=c[6]["f"]
c[6:7]=[{"f":f,"a":.25,"b":.82,"sp":1.0,"s":[["step",.1,.6],["step",.4,.6]]},
        {"f":f,"a":1.0,"b":2.92,"sp":1.4,"z":1.7,"zx":1,"zy":.42,"s":[["clank",.1,.5],["clank",1.2,.8]]}]
json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1)

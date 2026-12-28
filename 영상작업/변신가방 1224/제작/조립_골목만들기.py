"""골목 편 조립 json. 탑승은 보닛 앞 → 문 쪽으로 건너뛰는 지점(1.03초)에서 컷을 나누고, 뒤쪽은 확대해서 일부러 바꾼 화면처럼 보이게 한다."""
import json,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from 조립만들기 import mk
mk("골목_v1","골","c1_fast_02_색","c3_mix_01","c4a_mix_02","c4b_mix_01","c4z_mix_01","c5_mix_01","c2_mix_01",b=(.12,1.25,1.0))
p="조립_골목_v1.json"; d=json.load(open(p,encoding="utf-8")); c=d["cuts"]; f=c[6]["f"]
c[6:7]=[{"f":f,"a":.2,"b":1.03,"sp":1.0,"s":[["step",.2,.6],["step",.6,.6]]},
        {"f":f,"a":1.09,"b":1.78,"sp":.9,"z":1.7,"zx":1,"zy":.42,"s":[["clank",.3,.6]]}]
json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1)

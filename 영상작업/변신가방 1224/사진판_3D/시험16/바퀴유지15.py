"""492장에서 바퀴·뼈대 모형이 통짜 차체로 바뀌며 차 밑 앞바퀴가 한 장 만에 사라지던 것을 막는다: 492~502는 491장의 보임/숨김을 그대로 쓴다(503은 새 컷). r12.py와 같은 인자"""
import os
H0=os.path.dirname(os.path.abspath(__file__)); SRC15_=open(os.path.join(H0,'r12.py'),encoding='utf-8').read(); I15_=SRC15_.index('for f_ in FR_:')
exec(compile(SRC15_[:I15_],'r12.py','exec'))
_pk15_=pose9; HID15_={}
def cut15_(f): return max(j for j in range(len(CN)) if f>=F0[j])
for q in (491,492): _pk15_(q,cut15_(q)); HID15_[q]={o.name:o.hide_render for o in bpy.data.objects}
KEEP15_={n:h for n,h in HID15_[491].items() if n in HID15_[492] and h!=HID15_[492][n] and n.split('.')[0] not in('vol','drp','pf','spk','chip')}
print('바꿔 둘 것',len(KEEP15_),sorted({n.split('.')[0] for n in KEEP15_}),flush=True)
def pose9(f,cut):
    _pk15_(f,cut)
    if 492<=f<=502:
        for n,h in KEEP15_.items(): bpy.data.objects[n].hide_render=h
exec(compile(SRC15_[I15_:],'r12.py','exec'))

# 배경이 프레임 사이에 움직인 양(px) 재기: run.py motion.py build|build_v1 [core_v1]
import sys, importlib, numpy as np
if sys.argv[-1]=='core_v1': sys.modules['core']=importlib.import_module('core_v1')
name=sys.argv[-2] if sys.argv[-1]=='core_v1' else sys.argv[-1]; b=importlib.import_module(name)
class Stop(Exception): pass
got={}
def cap_(fr,M,*a): got['M']=M; raise Stop
fn='base' if hasattr(b,'base') else 'bg'; setattr(b,fn,cap_); P=np.array([[0,1080,0,1080],[226,226,1452,1452],[1,1,1,1.]]); prev=None; D=[]
for i in range(int(b.TOTAL*30)):
    t=i/30; k=max(j for j in range(len(b.SC)) if b.ST[j]<=t+1e-6)
    got.clear()
    try: b.scene(k,t)
    except Stop: pass
    M=got.get('M')
    if M is not None and prev is not None and prev[0]==k: D.append((t,np.abs((M@P-prev[1]@P)[:2]).max()))
    prev=(k,M) if M is not None else None
v=np.array([d for _,d in D]); print(name,'평균 %.2fpx/프레임, 최대 %.1fpx, 5px 넘는 프레임 %d개 / %d'%(v.mean(),v.max(),(v>5).sum(),len(v)),'| 큰 곳:',[(round(t,2),round(d,1)) for t,d in D if d>5][:14])

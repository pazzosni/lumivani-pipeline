# -*- coding: utf-8 -*-
"""저녁 그림을 원본에 맞추고 어긋남을 잰다. python 재기13.py F|BG 이름... -> 맞춤/이름.png, 재기.jsonl"""
import sys,os,json,cv2,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(os.path.dirname(H),'시험12')); import comp12 as c
kind=sys.argv[1]; R=c.rd(os.path.join(H,'..','시험9',kind+'.png'))[...,:3]; h,w=R.shape[:2]; os.makedirs(os.path.join(H,'맞춤'),exist_ok=True)
PT={'건물 왼쪽 위 모서리':(416,103),'건물 안쪽 모서리':(545,215),'가로등 1':(31,309),'가로등 2':(237,409)}
if kind=='F': PT.update({'차 지붕':(515,705),'차 앞 왼쪽':(75,880),'차 거울':(745,795),'차 뒤 오른쪽':(860,800)})
else: PT.update({'도로 흰 선 끝':(530,1300),'도로 먼 흰 선':(420,1010)})
E=lambda x:c.edge(x,1.2)
def off(q,p,r=40,s=36):                                   # 점 둘레 조각이 몇 픽셀 옮겨졌나
    x,y=p; x=min(max(x,r+s),w-r-s); y=min(max(y,r+s),h-r-s); a,b=E(R)[y-r:y+r,x-r:x+r],E(q)[y-r-s:y+r+s,x-r-s:x+r+s]; m=cv2.matchTemplate(b,a,cv2.TM_CCOEFF_NORMED); _,v,_,l=cv2.minMaxLoc(m); return [l[0]-s,l[1]-s,round(float(v),2)]
for n in sys.argv[2:]:
    q=c.rd(os.path.join(H,'그림13',n+'.png'))[...,:3]; b=None
    for ss,ini in(((8,4,2),False),((2,),False),((2,),True)):
        o,s,M=c.align(q,R,ss=ss,ini=ini); v=float(s.mean())-.15*float((s<.35).mean())
        if b is None or v>b[0]: b=(v,o,M)
    v,o,M=b; c.wr(os.path.join(H,'맞춤',n+'.png'),o); q0=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA)
    d=dict(name=n,score=round(v,3),move=[round(float(t)*w/540,1) for t in M[:,2]],before={k:off(q0,p) for k,p in PT.items()},after={k:off(o,p) for k,p in PT.items()})
    open(os.path.join(H,'재기.jsonl'),'a',encoding='utf-8').write(json.dumps(d,ensure_ascii=False)+'\n')
    print(n,'점수',d['score'],'밀림',d['move'],'\n   전',d['before'],'\n   후',d['after'],flush=True)

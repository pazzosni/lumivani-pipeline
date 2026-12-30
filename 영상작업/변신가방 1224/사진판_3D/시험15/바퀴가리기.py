# 휠 디자인이 바뀐 열쇠에서 바퀴 부분만 안 쓰게 한다(투명값 0). 원본은 keyok_바퀴가리기전/
import os,shutil,cv2,numpy as np,comp12 as c
N=[n.split('.')[0] for n in open('ps/names.txt').read().split('\n')]; os.makedirs('keyok_바퀴가리기전',exist_ok=True)
BODY=('pl','pf','fender','door','sill','bat','lamp','nose','hood','grille','intake','quarter','scoop','roof','glass','window','mirror','sea','hoop','in2','tub','flr','frm','cr','sh','st','dash')
for f in(422,443,453,464,474,485):
    p=f'keyok/{f:04d}.png'; b=f'keyok_바퀴가리기전/{f:04d}.png'
    if not os.path.exists(b): shutil.copy2(p,b)
    a=c.ps(f); o=a["oid"]; W=np.array([False]+[n in('tyr','rim') for n in N])[o]
    n,lab,st,_=cv2.connectedComponentsWithStats(W.astype('u1')); i=1+np.argmax(st[1:,4]); pt=np.argwhere(lab==i)[:,::-1].astype('i4'); h=np.zeros(o.shape,'u1'); cv2.fillConvexPoly(h,cv2.convexHull(pt),1)
    ok=np.array([False]+[not any(n==x or n.startswith(x+'_') or (len(x)>4 and n.startswith(x)) for x in BODY) for n in N])[o]&(h>0)
    u,q=np.unique(o[ok],return_counts=True); d={}
    for k,v in zip(u,q): d[N[k-1]]=d.get(N[k-1],0)+int(v)
    print(f,int(ok.sum()),sorted(d.items(),key=lambda t:-t[1])[:9]); x=c.rd(b); x[...,3][cv2.dilate(ok.astype('u1'),np.ones((5,5)))>0]=0; c.wr(p,x)

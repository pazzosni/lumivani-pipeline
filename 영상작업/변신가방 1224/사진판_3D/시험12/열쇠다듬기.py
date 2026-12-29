"""고른 열쇠의 '쓸 곳'(투명값)만 다듬는다. 사진 색은 그대로. 원본 keyok_처음/ -> keyok/
1) 렌더와 사진이 둘 다 평평하고 색도 비슷한 곳은 쓴다  2) 번호판이 사라진 곳은 안 쓴다  3) 휠 디자인이 바뀐 열쇠는 바퀴를 안 쓴다"""
import sys,cv2,numpy as np,comp12 as c
N=[n.split('.')[0] for n in open('ps/names.txt').read().split('\n')]; G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
BODY=('pl','pf','fender','door','sill','bat','lamp','nose','hood','grille','intake','quarter','scoop','roof','glass','window','mirror','sea','hoop','in2','tub','flr','frm','cr','sh','st','dash')
def dev(x): g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype('f4'); g=G(g,2); return np.sqrt(np.maximum(G(g*g,14)-G(g,14)**2,0))
for f in map(int,sys.argv[1:]):
    r=c.rd(f'key/{f:04d}.png')[...,:3]; x=c.rd(f'keyok_처음/{f:04d}.png'); o=x[...,:3]; a=c.ps(f); m=(a["oid"]>0)&~a["emi"]
    rr=c.ap(r,c.lut(r[m][None],o[m][None],np.ones((1,int(m.sum())),bool))); M=m.astype('f4'); w=G(M,10)+1e-3; d=np.abs((G(rr*M[...,None],10)-G(o.astype('f4')*M[...,None],10))/w[...,None]).max(2)
    flat=((9-np.maximum(dev(r),dev(o)))/3).clip(0,1)*((38-d)/12).clip(0,1); al=np.maximum(x[...,3]/255.,flat*m); n0=(x[...,3][m]<128).mean()
    pl=np.array([False]+[n.startswith('grille') or n.startswith('nose') for n in N])[a["oid"]]&(r.min(2)>170)&(o.max(2)<130); pl=cv2.morphologyEx(pl.astype('u1'),cv2.MORPH_OPEN,np.ones((7,7)))
    if pl.sum()>3000: al[cv2.dilate(pl,np.ones((35,35)))>0]=0
    if f in(422,443,453,464,474,485):
        W=np.array([False]+[n in('tyr','rim') for n in N])[a["oid"]]; n,lab,st,_=cv2.connectedComponentsWithStats(W.astype('u1')); i=1+np.argmax(st[1:,4]); h=np.zeros(m.shape,'u1'); cv2.fillConvexPoly(h,cv2.convexHull(np.argwhere(lab==i)[:,::-1].astype('i4')),1)
        ok=np.array([False]+[not any(n==b or n.startswith(b+'_') or (len(b)>4 and n.startswith(b)) for b in BODY) for n in N])[a["oid"]]&(h>0); al[cv2.dilate(ok.astype('u1'),np.ones((5,5)))>0]=0
    x[...,3]=(al*255).astype('u1'); c.wr(f'keyok/{f:04d}.png',x); print(f,'안 쓰던 곳 %.1f%% -> %.1f%%'%(n0*100,(x[...,3][m]<128).mean()*100),'번호판',int(pl.sum()),flush=True)

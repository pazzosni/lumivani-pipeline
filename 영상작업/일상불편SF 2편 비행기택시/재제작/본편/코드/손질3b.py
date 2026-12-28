from 움직임 import *
rd2=lambda f: cv2.imdecode(np.fromfile(pa(f),np.uint8),1); wr=lambda f,i: cv2.imencode(".png",i)[1].tofile(pa(f)); G2=lambda i,s: cv2.GaussianBlur(i,(0,0),s)
BX=[(640,455,772,628),(515,498,602,602)]; B=np.zeros((1536,864),np.float32)
for a,b,c,d in BX: B[b:d,a:c]=1
bx=G2(B,4)[...,None]
if sys.argv[1]=="1":
    sc=P3(1,None,0); q=S(); cabin(q,0,.03,1); nb=len(bgonly(sc).o); n=nb+len(q.o); q2=S(); claws(q2,0,0,0); nc=len(q2.o); rg=[nb+i+e for i,o in enumerate(q.o) if o[8] and o[8][0]=="tory" for e in (-1,0,1)]
    ID=trace(sc,CAM["3"],864,1536,None)[0].cpu().numpy(); k=((ID>=n)&(ID<n+nc))|np.isin(ID,rg); wm=G2(k.astype(np.float32),.8)[...,None]*(bx>.5)
    a=rd2("그림/3_a_w_01.png").astype(np.float32); nh=rd2("그림/3_nh.png").astype(np.float32); l=rd2("틀/3_갈고리.png").astype(np.float32)*.72
    ok=(np.abs(a-nh).max(2)<60).astype(np.float32)[...,None]; ok[B<1]=1; gg=lambda i: G2(i*ok,9)/G2(ok[...,0],9).clip(1e-3)[...,None]; nh=nh*(gg(a)/gg(nh).clip(1)).clip(.5,1.6)
    x=a*(1-bx)+nh*bx; x=x*(1-wm)+l*wm; wr("그림/3_붙임.png",x.clip(0,255).astype(np.uint8))
else:
    q=rd2("그림/"+sys.argv[2]).astype(np.float32)
    for f in ("3_a_w_01","3_탄뒤"): a=rd2("그림/%s.png"%f).astype(np.float32); m=(np.abs(a-q).max(2)<16).astype(np.float32)[...,None]; o=G2((a-q)*m,14)/(G2(m[...,0],14)[...,None]+.02); wr("그림/%s_갈.png"%f,(a*(1-bx)+(q+o)*bx).clip(0,255).astype(np.uint8))

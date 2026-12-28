# 날개 바람에 낙엽과 먼지가 바깥으로 밀려나는 모습을 밑그림에 넣는다. python 낙엽.py 컷(2|4b) 세기시작프레임  -> _작업/컷잎
import sys,os,math,cv2,numpy as np,re
k,t0=sys.argv[1],float(sys.argv[2]); src="_작업/"+k; dst=src+"잎"; os.makedirs(dst,exist_ok=True)
import 카메라값; c=카메라값.C[k]; e=np.array(c["eye"],float); f=np.array(c["look"],float)-e; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); q=math.tan(math.radians(c["hfov"]/2)); W,H=720,1280
def pr(p): v=p-e; z=v@f; return np.stack([(v@r)/z/q*W/2+W/2,-(v@u)/z/q*W/2+H/2],-1),z
R=np.random.default_rng(12); n=150; L=[]
while len(L)<n:
    a=R.uniform(0,2*math.pi); d=R.uniform(1.6,6.5); x,y=d*math.cos(a)*1.15,d*math.sin(a)
    if not (y<-1.25 or x<-2.4) or y>3: continue
    L.append((x,y,R.uniform(.025,.045),R.uniform(0,6.28),R.uniform(-14,14),R.uniform(1.4,3.6),R.uniform(0,44),R.uniform(.05,.45),R.uniform(1.6,3.2),R.integers(0,4),R.uniform(-.5,.5)))
COL=np.array([(48,96,140),(38,72,108),(62,128,166),(44,62,82)],float)
def leaf(l,t):
    x,y,s,a,w,v,dl,hz,hf,ci,sw=l; tt=max(t-t0-dl-1.6*math.hypot(x,y),0)/30; D=v*(1-math.exp(-1.5*tt))/1.5*min(1,tt*3)**.5; rr=math.hypot(x,y); dx,dy=x/rr,y/rr; px=x+dx*D-dy*sw*D; py=y+dy*D+dx*sw*D; sp=math.exp(-.9*tt)*min(1,tt*4); z=.012+hz*abs(math.sin(hf*tt*2.2))*sp; an=a+w*tt*sp; ti=(math.sin(5*tt+a)*.9)*min(1,tt*5)*sp
    U=np.array([math.cos(an),math.sin(an),0]); V=np.array([-math.sin(an)*math.cos(ti),math.cos(an)*math.cos(ti),math.sin(ti)]); o=np.array([px,py,z]); sh=[(1,0),(.45,.42),(-.5,.38),(-1,0),(-.5,-.38),(.45,-.42)]
    return np.array([o+s*(i*U+j*V) for i,j in sh]),COL[ci],np.array([[o[0]+s*(i*U[0]+j*V[0]),o[1]+s*(i*U[1]+j*V[1]),.002] for i,j in sh]),z
rng=np.random.default_rng(4); DU=[(R.uniform(0,6.28),R.uniform(2.0,3.2),R.uniform(0,40),R.uniform(1.2,2.4)) for _ in range(48)]
for i in range(81):
    b=cv2.imdecode(np.fromfile("%s/%03d.png"%(src,i),np.uint8),1).astype(np.float32); lu=cv2.GaussianBlur(b,(0,0),12).mean(2)
    M=np.zeros((H,W),np.float32)
    for a,d,dl,v in DU:                                                       # 낮게 깔려 밀려나는 옅은 먼지
        tt=max(i-t0-dl,0)/30
        if tt<=0: continue
        D=d+v*tt; p=np.array([D*math.cos(a)*1.1,D*math.sin(a),.10]); 
        if p[1]>-1.3 and abs(p[0])<2.6: continue
        (s,),(z,)=pr(p[None]); al=.17*min(1,tt*3)*math.exp(-1.6*tt); rad=(.35+.5*tt)/z/q*W/2
        if z<.6 or rad>400: continue
        x0,y0,x1,y1=[int(v) for v in (max(s[0]-2*rad,0),max(s[1]-rad,0),min(s[0]+2*rad,W),min(s[1]+rad,H))]
        if x1<=x0 or y1<=y0: continue
        Y,X=np.mgrid[y0:y1,x0:x1]; M[y0:y1,x0:x1]+=al*np.exp(-(((X-s[0])/rad)**2+((Y-s[1])/(rad*.42))**2)*1.6)
    M=M.clip(0,.3)[...,None]; b=b*(1-M)+np.float32((150,158,162))*M
    for l in L:
        A=np.zeros((H,W),np.float32); S=np.zeros((H,W),np.float32); ok=False
        for g in (0,.17,.33,.5):
            P,cc,Q,z=leaf(l,i+g); s,zz=pr(P); sq,_=pr(Q)
            if zz.min()<1.1 or s[:,0].max()<0 or s[:,0].min()>W or s[:,1].min()>H: continue
            ok=True; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(s*16).astype(np.int32)],255,cv2.LINE_AA,4); A+=m/1020.; m[:]=0; cv2.fillPoly(m,[np.round(sq*16).astype(np.int32)],255,cv2.LINE_AA,4); S+=m/1020.
        if not ok: continue
        x,y=np.nonzero(A.max(0)+S.max(0))[0],np.nonzero(A.max(1)+S.max(1))[0]
        if len(x)==0: continue
        sl=(slice(y[0],y[-1]+1),slice(x[0],x[-1]+1)); b[sl]*=1-.35*S[sl][...,None]; li=np.clip(lu[sl]/105,.5,1.3)[...,None]; b[sl]=b[sl]*(1-A[sl][...,None])+cc.astype(np.float32)*li*1.15*A[sl][...,None]
    cv2.imencode(".png",b.clip(0,255).astype(np.uint8))[1].tofile("%s/%03d.png"%(dst,i))

# -*- coding: utf-8 -*-
"""사람얹기.py 3 탑승영상 앉는영상 -> _작업_v2/3 (137장).  사람과 그 둘레만 영상에서 쓰고 나머지는 렌더+사진 배경을 그대로 쓴다. 문은 입체에서 잰 자리로 사람 앞을 가린다
사람얹기.py 6 정비사영상 [오른쪽으로 옮길 화소] -> _작업_v2/6a"""
import sys,os,cv2,math,numpy as np
R=lambda p:cv2.imdecode(np.fromfile(p,np.uint8),1).astype(np.float32); W=lambda p,x:cv2.imencode(".png",x.clip(0,255).round().astype(np.uint8))[1].tofile(p)
def vid(f):
    c=cv2.VideoCapture(f); o=[]
    while 1:
        k,x=c.read()
        if not k: return o
        o.append(x.astype(np.float32))
rn=np.random.default_rng(3); grain=lambda x:x+cv2.GaussianBlur(rn.normal(0,1,x.shape[:2]).astype(np.float32),(0,0),.6)[...,None]*2.6
if sys.argv[1]=="3":
    P=R("_작업_v2/3a/000.png"); A=vid(sys.argv[2])[:80]; B=vid(sys.argv[3])[:57]; os.makedirs("_작업_v2/3",exist_ok=True)
    e=np.array([-1.7,-5.3,1.55]); f=np.array([.12,-1,1.62])-e; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); q=math.tan(math.radians(23.5))
    def pr(p): v=np.array(p)-e; z=v@f; return ((v@r)/z/q*360+360,-(v@u)/z/q*360+640+70)
    def dr(t): x=min(max((t-3)/41,0),1); return max(1-(x*x*(3-2*x)),1e-4)
    def dm(t):                                          # 문이 가린 자리(움직임 번짐 포함)
        m=np.zeros((1280,720),np.float32)
        for s in (-.25,-.12,0,.12,.25):
            d=1.34*dr(t+s); k=min(dr(t+s)/.07,1); pts=np.float32([pr((d+x,-1.02-.05*k-y,.47+z)) for x in (-.644,.644) for y in (0,.062) for z in (.098,1.83)]); h=cv2.convexHull(pts); t_=np.zeros((1280,720),np.uint8); cv2.fillConvexPoly(t_,np.round(h*16).astype(np.int32),255,cv2.LINE_AA,4); m+=t_/255/5
        return cv2.GaussianBlur(m,(0,0),.7)
    x0,y0=pr((-.62,-1.0,.47+.11)); x1,y1=pr((.62,-1.0,.47+1.83)); print("문 구멍",x0,y0,x1,y1)
    for n in range(137):
        a=n<80; V=(A[n] if a else B[n-80]); D=np.abs(cv2.GaussianBlur(V,(0,0),2)-cv2.GaussianBlur(P,(0,0),2)).max(2); box=np.zeros((1280,720),np.uint8); box[590:1140,150:(480 if a else 440)]=1
        st=(D<14)&(box==0); g=np.array([np.median(P[...,c][st]/np.maximum(V[...,c][st],1)) for c in range(3)]); V=V*g; D=np.abs(cv2.GaussianBlur(V,(0,0),1.6)-cv2.GaussianBlur(P,(0,0),1.6)).max(2)
        m=((D>17)&(box>0)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); c,l,s,_=cv2.connectedComponentsWithStats(m)
        k=np.isin(l,[i for i in range(1,c) if s[i,4]>260]).astype(np.uint8); m=cv2.GaussianBlur(cv2.dilate(k,cv2.getStructuringElement(2,(19,19))).astype(np.float32),(0,0),4)[...,None]
        if not a: h=np.zeros((1280,720),np.float32); h[752:812,240:318]=1; m=np.maximum(m,cv2.GaussianBlur(h,(0,0),4)[...,None])   # 가방 손잡이의 가는 봉까지
        base=P if a else R("_작업_v2/3b/%03d.png"%(n-80))
        if not a: m=m*(1-dm(n-80))[...,None]
        W("_작업_v2/3/%03d.png"%n,base*(1-m)+grain(V)*m)
else:
    A=vid(sys.argv[2])[:81]; dx=int(sys.argv[3]) if len(sys.argv)>3 else 0; os.makedirs("_작업_v2/6a",exist_ok=True); bg=np.median(A[0][:200],axis=(0,1)); print("바탕색",bg)
    for n,V in enumerate(A):
        x=V/255; b=x[...,0]-x[...,2]; full=(bg[0]-bg[2])/255; a=1-np.clip((b/full-.16)/.50,0,1); c,l,s,_=cv2.connectedComponentsWithStats((a>.4).astype(np.uint8)); i=1+np.argmax(s[1:,4]); a=a*cv2.dilate((l==i).astype(np.uint8),np.ones((7,7)))
        y=x-(1-a)[...,None]*bg/255; y[...,0]=np.minimum(y[...,0],np.maximum(y[...,1],y[...,2])*1.02+.0); M=np.float32([[.96,0,600*.04+dx],[0,.96,1322-.96*1278]]); y=cv2.warpAffine(y,M,(720,1280)); a=cv2.warpAffine(a.astype(np.float32),M,(720,1280))[...,None]
        y=y*.84+(y@np.float32([.114,.587,.299]))[...,None]*.16
        B=R("_작업_v2/6a_사람없음/%03d.png"%n)/255; ys,xs=np.where(a[...,0]>.5); F=ys.max(); sh=np.zeros((1280,720),np.float32)
        if n==0: fx=int(np.mean(xs[ys>F-60])); F0=F
        for (ox,oy,rx,ry,d) in ((-40,-22,62,11,.5),(35,-28,60,10,.5),(0,-20,150,30,.35)): t=np.zeros_like(sh); cv2.ellipse(t,(fx+ox,F0+oy),(rx,ry),0,0,360,1.,-1); sh=1-(1-sh)*(1-d*cv2.GaussianBlur(t,(0,0),ry*.7))
        W("_작업_v2/6a/%03d.png"%n,grain((B*(1-sh[...,None])*(1-a)+np.clip(y,0,1))*255))

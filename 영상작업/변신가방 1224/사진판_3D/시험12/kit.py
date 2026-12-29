"""빽빽한 기계 부품 묶음을 코드로 만든다. 묶음 하나 = 부품 100개 안팎을 한 메시로."""
import numpy as np, math
def rotm(ax,a):
    c,s=math.cos(a),math.sin(a); return np.array({"X":[[1,0,0],[0,c,-s],[0,s,c]],"Y":[[c,0,s],[0,1,0],[-s,0,c]],"Z":[[c,-s,0],[s,c,0],[0,0,1]]}[ax],float)
class Mesh:
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.n=0; s.parts=0
    def add(s,v,f,m): s.v.append(np.asarray(v,float)); s.f+= [tuple(i+s.n for i in q) for q in f]; s.m+=[m]*len(f); s.n+=len(v); s.parts+=1
    def box(s,c,d,m=0,R=None,ch=.12):
        d=np.asarray(d,float)/2; k=min(d)*2*ch; v=[]; ix={}
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    for a in range(3):
                        q=d-k; q[a]=d[a]; ix[sx,sy,sz,a]=len(v); v.append(q*(sx,sy,sz))
        f=[]
        for a in range(3):
            b,c_=[(1,2),(2,0),(0,1)][a]
            for sg in(-1,1):
                q=[]
                for sb,sc in((-1,-1),(1,-1),(1,1),(-1,1)):
                    w=[0,0,0]; w[a]=sg; w[b]=sb; w[c_]=sc; q.append(ix[(*w,a)])
                f.append(q if sg>0 else q[::-1])
            for sb in(-1,1):
                for sc in(-1,1):
                    w0=[0,0,0]; w0[a]=-1; w0[b]=sb; w0[c_]=sc; w1=list(w0); w1[a]=1; q=[ix[(*w0,b)],ix[(*w1,b)],ix[(*w1,c_)],ix[(*w0,c_)]]; f.append(q if sb*sc<0 else q[::-1])
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1): q=[ix[sx,sy,sz,a] for a in range(3)]; f.append(q if sx*sy*sz>0 else q[::-1])
        v=np.array(v); v=v@R.T if R is not None else v; s.add(v+np.asarray(c,float),f,m)
    def cyl(s,c,r,l,ax="Z",m=0,n=16,R=None,prof=None):
        prof=prof or [(0,-.5),(r*.88,-.5),(r,-.5+min(.2,.12*r/l)),(r,.5-min(.2,.12*r/l)),(r*.88,.5),(0,.5)]; a=np.arange(n)*2*math.pi/n; v=[]; f=[]
        for q,z in prof: v+=[(q*math.cos(t),q*math.sin(t),z*l) for t in a]
        for i in range(len(prof)-1): f+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
        v=np.array(v)@{"Z":np.eye(3),"X":rotm("Y",math.pi/2),"Y":rotm("X",math.pi/2)}[ax].T; v=v@R.T if R is not None else v; s.add(v+np.asarray(c,float),f,m)
    def gear(s,c,r,w,ax="Y",m=1,n=18):
        a=np.arange(n*4)*2*math.pi/(n*4); k=np.tile([1,1,.84,.84],n)*r; v=[]; f=[]; N=n*4
        for z,q in((-w/2,None),(w/2,None)): v+=[(k[i]*math.cos(a[i]),k[i]*math.sin(a[i]),z) for i in range(N)]+[(r*.62*math.cos(t),r*.62*math.sin(t),z) for t in a]+[(r*.62*math.cos(t),r*.62*math.sin(t),z*.45) for t in a]+[(0,0,z*.45)]
        B=3*N+1
        f+=[(i,(i+1)%N,B+(i+1)%N,B+i) for i in range(N)]
        for o,sg in((0,-1),(B,1)):
            for i in range(N):
                j=(i+1)%N
                for q in((o+i,o+j,o+N+j,o+N+i),(o+N+i,o+N+j,o+2*N+j,o+2*N+i),(o+2*N+i,o+2*N+j,o+3*N)): f.append(q if sg>0 else q[::-1])
        v=np.array(v)@{"Z":np.eye(3),"X":rotm("Y",math.pi/2),"Y":rotm("X",math.pi/2)}[ax].T; s.add(v+np.asarray(c,float),f,m); s.cyl(c,r*.2,w*1.5,ax,2,12)
    def pipe(s,P,r,m=3,n=8,st=6):
        P=np.asarray(P,float); Q=[]
        for i in range(len(P)-1):
            a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
            for u in np.arange(st)/st: Q.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
        Q.append(P[-1]); Q=np.array(Q); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; v=[]; up=np.array([.13,.21,.97])
        for q,t in zip(Q,T): x=np.cross(t,up); x/=np.linalg.norm(x)+1e-9; y=np.cross(t,x); v+=[q+r*(math.cos(k)*x+math.sin(k)*y) for k in np.arange(n)*2*math.pi/n]
        s.add(v,[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(len(Q)-1) for j in range(n)],m)
# ---- v9: 장난감처럼 보이던 각진 관·굵은 모따기를 없애고, 실제 기계의 이음쇠를 붙인다 ----
_box,_cyl,_pipe=Mesh.box,Mesh.cyl,Mesh.pipe
def box9(s,c,d,m=0,R=None,ch=.12):
    lim=min(np.asarray(d,float)); soft=ch>=.4 and lim>.06
    if soft: return s.rbox(c,d,m,R,k=min(d)*min(ch,.45)*.9)
    _box(s,c,d,m,R,min(ch,max(.0022,min(.0045,lim*.10))/lim))
def cyl9(s,c,r,l,ax="Z",m=0,n=16,R=None,prof=None):
    if prof is None and n<=8 and r<.022:              # 볼트: 와셔 + 육각머리 + 파인 홈
        _cyl(s,c,r*1.32,l*.72,ax,m,24,R); _cyl(s,c,r,l,ax,m,6,R,[(0,-.5),(r*.90,-.5),(r,-.42),(r,.42),(r*.90,.5),(r*.50,.5),(r*.46,.30),(0,.30)]); return
    if n==6: return _cyl(s,c,r,l,ax,m,6,R,prof)
    if prof is None: b=min(.0025,r*.12,l*.2); prof=[(0,-.5),(r-b,-.5),(r-b*.3,-.5+b*.3/l),(r,-.5+b/l),(r,.5-b/l),(r-b*.3,.5-b*.3/l),(r-b,.5),(0,.5)]
    _cyl(s,c,r,l,ax,m,max(n,64 if r>.08 else 40),R,prof)
def pipe9(s,P,r,m=3,n=8,st=6):
    P=np.asarray(P,float); k=len(P)>30; _pipe(s,P,r,m,max(n,18),max(st,4) if k else max(st,14))
    if k or r>.03: return
    for a,b in((P[0],P[1]),(P[-1],P[-2])):             # 호스 끝 이음쇠
        z=(b-a)/(np.linalg.norm(b-a)+1e-9); x=np.cross(z,[.13,.21,.97]); x/=np.linalg.norm(x)+1e-9; Q=np.stack([x,np.cross(z,x),z],1)
        _cyl(s,a+z*r*1.2,r*1.32,r*3.2,"Z",1,28,Q,[(0,-.5),(r*1.2,-.5),(r*1.32,-.44),(r*1.32,-.1),(r*1.16,-.06),(r*1.16,.05),(r*1.28,.09),(r*1.28,.40),(r*1.1,.5),(0,.5)]); _cyl(s,a-z*r*.5,r*1.62,r*1.0,"Z",1,6,Q)
Mesh.box,Mesh.cyl,Mesh.pipe=box9,cyl9,pipe9
def rbox(s,c,d,m,R=None,k=.02,n=5):
    """모서리가 둥근 상자(가죽 쿠션, 주물 몸통)"""
    d=np.asarray(d,float)/2; k=min(k,min(d)*.95); a=np.linspace(0,1,n+1)
    def ax(h): e=h-k; o=k*np.sin(a*math.pi/4*1.0)/math.sin(math.pi/4); return np.unique(np.round(np.concatenate([-(e+o),[0.] if e>k else [],(e+o)]),7))
    V_=[];F_=[];cnt=0
    for i in range(3):
        u,v=[(1,2),(2,0),(0,1)][i]; gu,gv=ax(d[u]),ax(d[v]); nu,nv=len(gu),len(gv)
        for sg in(-1,1):
            G=np.zeros((nu*nv,3)); A,B=np.meshgrid(gu,gv,indexing="ij"); G[:,u]=A.ravel(); G[:,v]=B.ravel(); G[:,i]=sg*d[i]; V_.append(G)
            for p in range(nu-1):
                for q in range(nv-1): w=(p*nv+q,(p+1)*nv+q,(p+1)*nv+q+1,p*nv+q+1); F_.append(tuple(cnt+x for x in(w if sg>0 else w[::-1])))
            cnt+=nu*nv
    G=np.vstack(V_); I=np.clip(G,-(d-k),d-k); D=G-I; G=I+D/np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1e-9)*k
    _,ix,inv=np.unique(np.round(G,5),axis=0,return_index=True,return_inverse=True); G=G[ix]; inv=inv.ravel(); f=[tuple(int(inv[x]) for x in q) for q in F_]; f=[q for q in f if len(set(q))==4]
    G=G@R.T if R is not None else G; s.add(G+np.asarray(c,float),f,m)
Mesh.rbox=rbox
def sweep(s,prof,a0,a1,m,n=24,c=(0,0,0),caps=True):
    """단면(반지름,y)을 y축 둘레로 a0~a1 만큼 돌린 덩어리"""
    k=len(prof); v=[]; f=[]
    for a in np.linspace(a0,a1,n+1): v+=[(r*math.cos(a),y,r*math.sin(a)) for r,y in prof]
    f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n) for j in range(k)]
    if caps: f+=[tuple(range(k))[::-1],tuple(n*k+j for j in range(k))]
    s.add(np.array(v)+np.asarray(c,float),f,m)
Mesh.sweep=sweep
def greeble(s,c,d,ax,sg,seed,n=14,ms=(0,1,2),bolt=1):
    """한 면에 실제 기계처럼 줄 맞춘 작은 덮개·보강 살·마개·볼트를 붙인다. c,d: 면 가운데와 크기(두 방향), ax: 면이 바라보는 축"""
    g=np.random.default_rng(seed); u,v=[(1,2),(0,2),(0,1)][ax]
    def P(a,b,h): p=np.array(c,float); p[u]+=a; p[v]+=b; p[ax]+=sg*h; return p
    def D(a,b,h): q=np.zeros(3); q[u]=a; q[v]=b; q[ax]=h; return q
    A="XYZ"[ax]; busy=[]
    for i in range(n*6):
        if len(busy)>=n: break
        w=g.choice([.03,.045,.06,.09]); h=g.choice([.022,.03,.045]); 
        if w>d[0]*.8 or h>d[1]*.8: continue
        a=round(g.uniform(-(d[0]-w)/2,(d[0]-w)/2)/.012)*.012; b=round(g.uniform(-(d[1]-h)/2,(d[1]-h)/2)/.012)*.012
        if any(abs(a-x)<(w+q)/2+.004 and abs(b-y)<(h+r)/2+.004 for x,y,q,r in busy): continue
        busy.append((a,b,w,h)); k=g.integers(0,5); m=int(g.choice(ms))
        if k<=1:                                      # 볼트로 조인 덮개판
            s.rbox(P(a,b,.004),D(w,h,.010),m,k=.0035,n=2); [s.cyl(P(a+x*(w/2-.006),b+y*(h/2-.006),.010),.0035,.006,A,bolt,8) for x in(-1,1) for y in(-1,1)]
        elif k==2: s.cyl(P(a,b,.006),h*.42,.016,A,m,28); s.cyl(P(a,b,.015),h*.24,.010,A,bolt,8 if h<.04 else 24)
        elif k==3: [s.rbox(P(a+x,b,.006),D(.005,h,.014),m,k=.002,n=2) for x in np.arange(-w/2+.004,w/2,.011)]
        else: s.pipe([P(a-w/2,b,.004),P(a-w/4,b+h*.3,.016),P(a+w/4,b-h*.3,.016),P(a+w/2,b,.004)],.004,3 if g.random()<.6 else m,10,8)
Mesh.greeble=greeble
# 재질 번호: 0 어두운 틀, 1 밝은 강철, 2 황동, 3 검은 호스, 4 중간 회색, 5 차 색 도장
def module(seed,L,W,H,dens=1.):
    g=np.random.default_rng(seed); M=Mesh(); U=g.uniform; u=min(L,W,H)
    M.box((0,0,0),(L*.80,W*.62,H*.60),0,ch=.08)
    for sy in(-1,1): M.box((0,sy*W*.33,U(-.1,.1)*H),(L*.96,W*.07,H*.20),4); M.box((U(-.1,.1)*L,sy*W*.33,H*.34),(L*.7,W*.05,H*.08),1)
    n=int(7*dens)
    for i in range(n):                                             # 갈비뼈
        x=(i+.5)/n*L*.92-L*.46; M.box((x,0,H*.02),(L*.035,W*U(.72,.92),H*U(.62,.9)),int(g.choice([0,4,1],p=[.5,.35,.15])),ch=.2)
    for i in range(int(10*dens)):                                  # 실린더
        x,y,z=U(-.4,.4)*L,g.choice([-1,1])*U(.30,.46)*W,U(-.38,.42)*H; l=U(.18,.42)*L; r=U(.035,.075)*u; M.cyl((x,y,z),r,l,"X",4,14); M.cyl((x+l*.7,y,z),r*.55,l*.6,"X",1,12); M.cyl((x-l*.5,y,z),r*1.35,r*.8,"X",2 if U()<.35 else 0,14)
    for i in range(int(7*dens)): ax=g.choice(["Y","X","Z"],p=[.45,.3,.25]); p=np.array([U(-.42,.42)*L,U(-.42,.42)*W,U(-.4,.42)*H]); k={"X":0,"Y":1,"Z":2}[ax]; p[k]=g.choice([-1,1])*[L,W,H][k]*U(.40,.49); M.gear(p,U(.10,.24)*u,U(.03,.06)*u,ax,int(g.choice([1,4,2],p=[.55,.35,.1])),int(g.integers(12,22)))
    for i in range(int(34*dens)):                                  # 작은 판과 상자
        k=g.integers(0,3); p=np.array([U(-.46,.46)*L,U(-.46,.46)*W,U(-.44,.46)*H]); p[k]=g.choice([-1,1])*[L,W,H][k]*U(.38,.5); d=U(.03,.20,3)*u; d[k]*=.4; M.box(p,d*[1.7,1,1],int(g.choice([0,1,4,2],p=[.42,.2,.34,.04])),rotm("XYZ"[k],g.choice([0,0,0,.4,-.4,.8])))
    for i in range(int(7*dens)):                                   # 호스
        p=np.array([U(-.45,.45)*L,U(-.4,.4)*W,U(-.4,.45)*H]); P=[p]
        for _ in range(4): p=np.clip(p+[U(-.28,.28)*L,U(-.4,.4)*W,U(-.35,.35)*H],[-.5*L,-.5*W,-.48*H],[.5*L,.5*W,.5*H]); P.append(p)
        P=np.array(P); P[:,1]=np.sign(P[:,1]+1e-3)*np.maximum(abs(P[:,1]),.36*W); M.pipe(P,U(.012,.026)*u,int(g.choice([3,1,2],p=[.6,.25,.15])))
    for i in range(int(26*dens)): p=[U(-.46,.46)*L,g.choice([-1,1])*.365*W,g.choice([-.1,.1,.34,.0])*H]; M.cyl(p,.016*u,.03*u,"Y",1,6)
    return M

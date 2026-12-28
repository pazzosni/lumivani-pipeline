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

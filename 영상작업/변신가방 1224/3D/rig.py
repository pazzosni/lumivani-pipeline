# 판을 작은 타일로 쪼개고, 경첩으로 이어진 나무 구조를 만들어 접힌 상태 -> 펼친 상태를 강체 회전만으로 계산
import math,sys,bpy; from mathutils import Vector as V,Matrix as M,Quaternion as Q
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__))); import car
MAX=.40
def area(p):
    c=sum(p,V())/len(p); a=V()
    for i in range(len(p)): a+=(p[i]-c).cross(p[(i+1)%len(p)]-c)
    return a.length/2
def cut(poly,ax,v):
    A,B=[],[]
    for i in range(len(poly)):
        p,q=poly[i],poly[(i+1)%len(poly)]; a,b=p[ax]-v,q[ax]-v
        if a<=1e-6: A.append(p)
        if a>=-1e-6: B.append(p)
        if a*b<-1e-12: x=p.lerp(q,a/(a-b)); A.append(x); B.append(x)
    return A,B
def split(poly):
    """차 전체에 이어지는 반듯한 격자선(앞뒤 x, 좌우 y, 위아래 z)으로만 자른다. 조각이 너무 작아지면 자르지 않는다"""
    c=sum(poly,V())/len(poly); n=V()
    for i in range(len(poly)): n+=(poly[i]-c).cross(poly[(i+1)%len(poly)]-c)
    n.normalize(); L=[poly]
    planes=[(0,x*.40-2.0) for x in range(11)]
    if abs(n.x)>.75: planes=[]
    planes+=[(1,y) for y in (-.31,.31)] if abs(n.y)<.75 else [(2,.60)]
    for ax,v in planes:
        o=[]
        for p in L:
            if len(p)<3: continue
            A,B=cut(p,ax,v)
            if len(A)>2 and len(B)>2 and min(area(A),area(B))>.012 and min(max((a-b).length for a in q for b in q) and area(q)/max((a-b).length for a in q for b in q) for q in (A,B))>.035: o+=[A,B]
            else: o.append(p)
        L=o
    return L
FC=[]
for n,v,m in car.tris():
    p=[V(x) for x in v]; c=sum(p,V())/len(p); nr=V()
    for i in range(len(p)): nr+=(p[i]-c).cross(p[(i+1)%len(p)]-c)
    a=nr.length; nr.normalize()
    if nr.dot(c-V((c.x*.8,0,.45)))<0: nr=-nr
    FC.append((n,p,nr,a,m))
def vn(q,nr,m):
    o=V()
    for _,p,k,a,mm in FC:
        if k.dot(nr)>.80 and (mm=="glass")==(m=="glass") and any((x-q).length<1e-4 for x in p): o+=k*a
    return o.normalized()
SM={n:[(q,vn(q,nr,m)) for q in p] for n,p,nr,a,m in FC}
def smooth(n,q):
    o=V()
    for v,k in SM[n]: o+=k/max(1e-5,(v-q).length)**1.6
    return o.normalized()
T=[]
for n,v,m in car.tris():
    for k,p in enumerate(split([V(x) for x in v])):
        c=sum(p,V())/len(p); nr=V()
        for i in range(len(p)): nr+=(p[i]-c).cross(p[(i+1)%len(p)]-c)
        nr.normalize(); fn=next(k for a,_,k,_,_ in FC if a==n)
        if nr.dot(fn)<0: nr=-nr; p=p[::-1]
        T.append(dict(f=n,n="%s_%d"%(n,k),p=p,m=m,c=c,nr=nr))
def shared(a,b):
    best=None
    for i in range(len(a)):
        p,q=a[i],a[(i+1)%len(a)]; L=(q-p).length
        if L<.06: continue
        u=(q-p)/L
        for j in range(len(b)):
            r,s=b[j],b[(j+1)%len(b)]
            dr=(r-p)-u*(r-p).dot(u); ds=(s-p)-u*(s-p).dot(u)
            if dr.length>.012 or ds.length>.012: continue
            x,y=sorted((max(0,min(L,(r-p).dot(u))),max(0,min(L,(s-p).dot(u)))))
            if y-x>.07 and (best is None or y-x>best[2]): best=(p+u*(x+y)/2,u,y-x)
    return best
N=len(T); adj=[[] for _ in T]
for i in range(N):
    for j in range(i+1,N):
        if (T[i]["c"]-T[j]["c"]).length<1.4:
            h=shared(T[i]["p"],T[j]["p"])
            if h: adj[i].append((j,h)); adj[j].append((i,h))
# 네 묶음의 뿌리: 앞, 뒤, 왼쪽, 오른쪽 (모두 차 아래쪽 = 뼈대에 붙은 자리)
seeds=[V((2.25,0,.2)),V((-2.2,0,.35)),V((0,.95,.2)),V((0,-.95,.2))]
import heapq
root={};h=[]
for g,s in enumerate(seeds):
    i=min((i for i in range(N) if i not in root),key=lambda i:(T[i]["c"]-s).length); root[i]=g; T[i].update(par=None,g=g,d=0); heapq.heappush(h,(0,i))
seen=set(); order=[]
while h:
    d,i=heapq.heappop(h)
    if i in seen: continue
    seen.add(i); order.append(i)
    for j,hg in adj[i]:
        nd=d+(T[i]["c"]-T[j]["c"]).length+.05
        if j not in seen and nd<T[j].get("cost",9e9): T[j].update(cost=nd,par=i,h=hg,g=T[i]["g"],d=T[i]["d"]+1); heapq.heappush(h,(nd,j))
if len(seen)<N: print("연결 안 된 타일",[T[i]["n"] for i in range(N) if i not in seen])
for i in order:
    t=T[i]
    if t["par"] is None: t["k"]=0; continue
    p=T[t["par"]]; hp,u,_=t["h"]; a=(p["c"]-hp); a=(a-u*a.dot(u)).normalized(); b=(t["c"]-hp); b=(b-u*b.dot(u)).normalized()
    ang=math.atan2(b.cross(a).dot(u),b.dot(a))         # b를 a(부모 쪽)로 겹치게 하는 회전
    t["k"]=p["k"]+1
    # 안쪽(차 속)으로 접히는 방향으로 돈다
    mid=Q(u,ang/2)@b
    if mid.dot(p["nr"])>0: ang=ang-math.copysign(2*math.pi,ang)
    t["ang"]=ang
def axis(t):
    b=max(((t["p"][i]-t["p"][j]) for i in range(len(t["p"])) for j in range(i)),key=lambda d:d.length); b=b-t["nr"]*b.dot(t["nr"]); return b.normalized()
cnt=[0]*4
for i in order: T[i]["lay"]=cnt[T[i]["g"]]; cnt[T[i]["g"]]+=1
for i in order:
    t=T[i]
    if t["par"] is None: continue
    p=T[t["par"]]; hp,u,_=t["h"]; fc=hp+Q(u,t["ang"])@(t["c"]-hp)
    # 접힌 상태에서 부모 판 바로 위에 겹쳐 쌓이도록 미끄러지는 양 (서랍처럼 나온 뒤 경첩으로 넘어간다)
    ea=Q(u,t["ang"])@axis(t); eb=axis(p); psi=math.atan2(ea.cross(eb).dot(p["nr"]),ea.dot(eb))
    if psi>math.pi/2: psi-=math.pi
    if psi<-math.pi/2: psi+=math.pi
    t["psi"]=psi; sg=1 if t["k"]%2 else -1
    t["sl"]=(p["c"]-fc)-p["nr"]*.0026*(t["lay"]-p["lay"])*sg
def ease(x):
    x=max(0,min(1,x)); return x*x*x*(x*(6*x-15)+10)
def pose(ts,te,packs,tm):
    """ts[i]=펼치기 시작, te=걸리는 시간, packs[g]=묶음의 위치 행렬(4x4), tm=현재"""
    W=[None]*N
    for i in order:
        t=T[i]
        if t["par"] is None: W[i]=packs[t["g"]]; continue
        x=(tm-ts[i])/te; sl=1-ease(x/.45); f=1-ease((x-.3)/.7); hp,u,_=t["h"]
        pc=T[t["par"]]["c"]; W[i]=W[t["par"]]@M.Translation(pc)@Q(T[t["par"]]["nr"],t["psi"]*sl).to_matrix().to_4x4()@M.Translation(hp-pc+t["sl"]*sl)@Q(u,t["ang"]*f).to_matrix().to_4x4()@M.Translation(t["c"]-hp)@Q().slerp(t["res"],sl).to_matrix().to_4x4()@M.Translation(-t["c"])
    return W
for t in T: t["res"]=Q()
rt={g:next(T[i] for i in order if T[i]["g"]==g) for g in range(4)}
for i in order:      # 접힌 판이 뿌리 판과 정확히 평행하게 겹치도록 보정
    t=T[i]
    if t["par"] is None: continue
    ch=[i]; 
    while T[ch[-1]]["par"] is not None: ch.append(T[ch[-1]]["par"])
    W=M.Identity(4)
    for j in ch[::-1][1:]:
        q=T[j]; hp,u,_=q["h"]; pp=T[q["par"]]; pc=pp["c"]; W=W@M.Translation(pc)@Q(pp["nr"],q["psi"]).to_matrix().to_4x4()@M.Translation(hp-pc+q["sl"])@Q(u,q["ang"]).to_matrix().to_4x4()@M.Translation(q["c"]-hp)@q["res"].to_matrix().to_4x4()@M.Translation(-q["c"])
    n=(W.to_3x3().inverted()@rt[t["g"]]["nr"]).normalized(); 
    if n.dot(t["nr"])<0: n=-n
    t["res"]=t["nr"].rotation_difference(n)
if __name__=="__main__":
    print("타일",N,"깊이",max(t["d"] for t in T),"묶음",[sum(t["g"]==g for t in T) for g in range(4)])
    W=pose([1]*N,1,[M.Identity(4)]*4,0)
    for g in range(4):
        ps=[W[i]@p for i in range(N) if T[i]["g"]==g for p in T[i]["p"]]
        print(g,[round(max(p[a] for p in ps)-min(p[a] for p in ps),2) for a in range(3)])

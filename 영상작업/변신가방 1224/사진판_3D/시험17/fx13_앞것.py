"""마지막 빛 다듬기(용어 3·4·9·10). ao13·lamp13 대신 이것 하나로 한다. 순서: 문짝 색 → 틈 그늘(김은 빼고) → 젖은 막의 반짝임 → 물 튐 → 김에 물드는 청록빛 → 전조등 빛줄기·바닥 빛·바닥에 비친 등 → 등 번짐
python fx13.py 입력폴더 출력폴더 k n [장목록]   OFF="A,R,P,V" 로 하나씩 끈다. 그다음 grade13.py"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); _s=open(os.path.join(H,'ao13.py'),encoding='utf-8').read(); exec(compile(_s[:_s.index('MEM={}')],'ao13_head','exec'))
import json,lamp13
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'; cv2.setNumThreads(1); off=lambda c:c in os.environ.get('OFF','').split(',')
cl=lambda x,a=0.,b=1.:np.clip(x,a,b); sst=lambda x,a,b:(lambda u:u*u*(3-2*u))(cl((x-a)/(b-a)))
Cy=np.array([.80,1.,.22],'f4'); BUL=np.array([1.,.93,.80],'f4')          # BGR
# ---------- 재료 ----------
def fbm3(n=96,seed=5,pw=1.9):
    r=np.random.default_rng(seed); o=np.zeros((n,n,n),'f4'); a=1.; q=np.fft.fftfreq(n)*n; k=np.sqrt(q[:,None,None]**2+q[None,:,None]**2+q[None,None,:]**2); k[0,0,0]=1e9
    F=np.fft.fftn(r.normal(0,1,(n,n,n)))*np.where((k>=3),k**-pw,0); o=np.real(np.fft.ifftn(F)).astype('f4'); return (o-o.mean())/o.std()
VOLS={}
def noise(P,s,pw=1.9):
    if pw not in VOLS: VOLS[pw]=np.pad(fbm3(pw=pw),((0,1),)*3,mode='wrap')
    VOL=VOLS[pw]
    q=(P*s)%1.*96; i=np.minimum(q.astype('i4'),95); f=q-i; f=f*f*(3-2*f); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+VOL[i[:,0]+a,i[:,1]+b,i[:,2]+c]*(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
    return o
ENVM=None
def env(d,lv):
    """저녁 하늘·건물 불빛에서 방향 d 로 비치는 빛. lv: 0 또렷, 1 흐림"""
    global ENVM
    if ENVM is None:
        p=os.path.join(H,'env_e.exr'); e=exr(p); e=np.stack([e[[k for k in e if k.split('.')[-1]==c][0]] for c in 'BGR'],-1).astype('f4'); ENVM=[cv2.GaussianBlur(e,(0,0),s,borderType=cv2.BORDER_REFLECT) for s in(1.2,30)]
    h,w=ENVM[0].shape[:2]; u=((np.arctan2(d[:,1],-d[:,0])+np.pi)/(2*np.pi)*w-.5)[None].astype('f4'); v=((.5-np.arcsin(cl(d[:,2],-1,1))/np.pi)*h-.5)[None].astype('f4'); a,b=[np.concatenate([cv2.remap(m,u[:,i:i+30000],v[:,i:i+30000],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0] for i in range(0,u.shape[1],30000)]) for m in ENVM]; return a*(1-lv[:,None])+b*lv[:,None]
def cam(VP):
    """카메라 자리와 화면 점의 시선"""
    I=np.linalg.inv(VP); C=np.linalg.svd(VP[[0,1,3]])[2][-1]; C=C[:3]/C[3]; return I,C
def rays(I,C,h,w,st=1):
    yy,xx=np.mgrid[0:h:st,0:w:st].astype('f8')+(st-1)/2; X=np.stack([(xx+.5)/w*2-1,1-(yy+.5)/h*2,np.full_like(xx,.5),np.ones_like(xx)],-1)@I.T; d=X[...,:3]/X[...,3:]-C; return d/np.linalg.norm(d,axis=-1,keepdims=True)
def prj(VP,P,h,w):
    q=np.c_[P,np.ones(len(P))]@VP.T; return (q[:,0]/q[:,3]*.5+.5)*w-.5,(.5-q[:,1]/q[:,3]*.5)*h-.5,q[:,3]
CASE=("sh","cr","neo","sub")
CASEK=np.where(np.array([x_.split('.')[0] in CASE for x_ in NM]),.35,1.).astype('f4')
class Fr:                                                 # 한 장의 자리 정보
    def __init__(s,f):
        s.Z,s.O,s.E,s.L=rd(f); z=np.load(os.path.join(H,'ps',f'{f:04d}.npz')); s.M,s.VP=z['M'],z['VP']; s.h,s.w=s.Z.shape; s.I,s.C=cam(s.VP); s.m=(s.O>0)&(s.O<=len(s.M))&(s.Z<1e9); s.st=still(s.O,s.L,f)
        s.o=s.O[s.m]; s.W=np.einsum('nij,nj->ni',s.M[s.o-1][:,:3],np.c_[s.L[s.m],np.ones(len(s.o),'f4')]).astype('f4'); s.T=np.full((s.h,s.w),1e9,'f4'); s.T[s.m]=np.linalg.norm(s.W-s.C,axis=1)
MEM={}
def omap(f):
    if f not in MEM:
        for q in [q for q in MEM if abs(q-f)>2]: del MEM[q]
        Z,O,E,LC=rd(f); h,w=Z.shape; z=cv2.resize(Z,(w//2,h//2),interpolation=cv2.INTER_NEAREST); o=np.maximum(ao(z,.05)*1.25,np.maximum(ao(z,.13)*1.15,ao(z,.32)*.62)); sk=cv2.dilate(SKIN[np.clip(O[::2,::2],0,len(NM)-1)].astype('u1'),np.ones((5,5)))>0
        o=np.where(sk,0,np.clip(o-.06,0,1)); o=cv2.bilateralFilter(o.astype('f4'),9,.25,4); MEM[f]=(cv2.GaussianBlur(o,(0,0),.9)*cv2.resize(still(O,LC,f),(w//2,h//2))).astype('f4')
    return MEM[f]
def aomap(f):
    c=[q for q in (0,)+CUT if q<=f][-1]; S_=0; W_=0
    for g_,wt in((f-1,.25),(f,.5),(f+1,.25)):
        if g_<33 or g_>604 or [q for q in (0,)+CUT if q<=g_][-1]!=c or not os.path.exists(os.path.join(H,'ps','%04d.exr'%g_)): continue
        S_=S_+omap(g_)*wt; W_+=wt
    return S_/W_
def door(x,f,F):
    d=cv2.GaussianBlur((DOOR[np.clip(F.O,0,len(NM)-1)]&(F.Z<1e9)).astype('f4'),(0,0),2.2)[...,None]
    if not(270<=f<=357 and d.max()>.1): return x
    l=(x@np.array([.114,.587,.299],'f4'))[...,None]; sm=cv2.GaussianBlur(l*d,(0,0),16)[...,None]/np.maximum(cv2.GaussianBlur(d,(0,0),16)[...,None],.05); l2=sm+(l-sm)*.55; y=l2*np.array([1.10,1.,.93],'f4')+(x-l)*.16; return x*(1-d)+y*d
# ---------- 3 반짝임: 젖은 자리는 거울처럼 얇은 물막, 마른 자리는 먼지 앉은 듯 뿌옇게 ----------
def wet(x,f,F,oc,steam):
    N3=np.zeros((F.h,F.w,3),'f4'); P=np.zeros((F.h,F.w,3),'f4'); P[F.m]=F.W; gx=np.zeros_like(P); gy=np.zeros_like(P); gx[:,1:-1]=P[:,2:]-P[:,:-2]; gy[1:-1]=P[2:]-P[:-2]; n=np.cross(gy,gx); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; V=P-F.C; V/=np.linalg.norm(V,axis=-1,keepdims=True)+1e-9
    n=np.where((n*V).sum(-1,keepdims=True)>0,-n,n); n=np.stack([cv2.GaussianBlur(cv2.medianBlur(n[...,i].astype('f4'),5),(0,0),2.5) for i in range(3)],-1); co=np.linalg.norm(n,axis=-1); co=cv2.erode(co.astype('f4'),np.ones((5,5))); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    e=np.linalg.norm(gx,axis=-1)+np.linalg.norm(gy,axis=-1); edge=cv2.dilate((e>.035*np.minimum(F.T,1e3)).astype('u1'),np.ones((7,7)))>0
    bad=SKIN|DOOR|np.array([x_.split('.')[0] in('pw','pg','ground','man','pf','chip','spk','vol','glass') for x_ in NM]); ok=F.m&~F.E&~bad[np.clip(F.O,0,len(NM)-1)]; o=F.O[ok]
    if not ok.any(): return x
    sc=np.linalg.norm(F.M[o-1][:,:3,0],axis=1)[:,None]; q=F.L[ok]*sc+((o*np.array([[.37],[.71],[.13]]))%1.).T; a=noise(q,.62,3.6)+.10*noise(q,1.3); w_=sst(a,-.55,.45)
    dr=[noise(q+np.array(v,'f4'),2.2,3.) for v in((0,0,0),(.31,.17,.6),(.7,.4,.2))]; nn=n[ok]+np.stack(dr,-1)*.014; nn/=np.linalg.norm(nn,axis=1,keepdims=True)
    v=V[ok]; c=cl(-(nn*v).sum(1)); r=v-2*(nn*v).sum(1,keepdims=True)*nn; fr=.09+.91*(1-c)**5; e_=env(r,.12+0*w_); occ=(1-cl(cv2.resize(oc,(F.w,F.h))*1.6))[ok]; dn=cl(r[:,2]*3+.55)
    gl=e_*(fr*w_**1.4*occ*dn*4.6)[:,None]; G=np.zeros((F.h,F.w,3),'f4'); G[ok]=gl; wm=np.zeros((F.h,F.w),'f4'); wm[ok]=w_; dm=np.zeros((F.h,F.w),'f4'); dm[ok]=1-w_
    a_=(cv2.resize(F.st,(F.w,F.h))*(1-steam)*cv2.GaussianBlur((np.where(edge,0,1)*sst(co,.93,.985)*CASEK[np.clip(F.O,0,len(NM)-1)]).astype('f4'),(0,0),1.6))[...,None]; G=cv2.GaussianBlur(G,(0,0),.7); wm=cv2.GaussianBlur(wm,(0,0),1.)[...,None]*a_; dm=cv2.GaussianBlur(dm,(0,0),1.)[...,None]*a_
    li=x**2.2; l=(x@np.array([.114,.587,.299],'f4'))[...,None]
    bl=cv2.GaussianBlur(x,(0,0),14*F.w/1080); hi=np.maximum(x-bl*1.05,0); dry=x-hi*.75; dry=dry*.80+(dry@np.array([.114,.587,.299],'f4'))[...,None]*np.array([.17,.19,.21],'f4')+.010; x=x*(1-dm*.85)+dry*dm*.85       # 마른 자리: 번쩍임을 눌러 뿌옇게
    x=np.maximum(x,0); li=(x*(1-.20*wm))**2.2+np.minimum(G,1.6)*a_*.62; return np.where(li>0,li,0)**(1/2.2)
# ---------- 9 물 튐: 1~3mm 방울이 빠르게 흩어져 줄기로 늘어진다 ----------
def splashes():
    r=np.random.default_rng(77); S_=[]
    def add(f0,x,y,n,v,sp=.10,dir=None,up=1.):
        a=r.uniform(0,2*np.pi,n) if dir is None else r.normal(dir,.5,n); s=np.minimum(v*r.gamma(2.2,.45,n),v*2.1); p=np.stack([x+np.cos(a)*sp,y+np.sin(a)*sp,np.full(n,.012)],1); w=np.stack([np.cos(a)*s,np.sin(a)*s,up*np.minimum(v*r.gamma(2.4,.42,n),v*2.)],1); S_.append((f0+r.uniform(0,1.6,n),p,w,r.uniform(.0007,.0024,n)*(1+1.2*(r.random(n)<.08)),r.uniform(.5,1.25,n)))
    add(75,.30,0,2600,1.55,.20); add(76,.30,.25,900,1.3); add(76,.30,-.25,900,1.3)
    for x_ in(1.35,-1.35):
        for y_ in(.95,-.95): add(197,x_,y_,1300,1.5,.15); add(405,x_,y_,700,1.2,.15)
    for i,f0 in enumerate((92,97,104,111)): add(f0,.3+.5*(-1)**i,.35*(-1)**(i//2),420,1.1)
    return [np.concatenate([np.atleast_1d(s[i]) for s in S_]) for i in range(5)]
SPL=None
def splash(x,f,F,steam):
    global SPL
    if SPL is None: SPL=splashes()
    f0,p,v,sz,br=SPL; T0=(f-f0)/30*.85; k=np.where((T0>0)&(T0<1.1))[0]
    if not len(k): return x
    def pos(t): t=np.maximum(t,0)[:,None]; q=p[k]+v[k]*(1-np.exp(-t*.9))/.9; q[:,2]+=-4.9*t[:,0]**2; return q
    sh=.24/30*.85; a,b=pos(T0[k]-sh),pos(T0[k]+sh); al=(b[:,2]>.0); k2=np.where(al)[0]; a,b=a[k2],b[k2]; a[:,2]=np.maximum(a[:,2],.002)
    if not len(k2): return x
    ua,va,qa=prj(F.VP,a,F.h,F.w); ub,vb,qb=prj(F.VP,b,F.h,F.w); fpx=abs(F.VP[:2,:3]).max()*F.h/2; foc=np.linalg.norm(F.VP[1,:3])*F.h/2; s_=sz[k][k2]; B_=br[k][k2]; D=np.linalg.norm((a+b)/2-F.C,axis=1); L=np.zeros((F.h,F.w),'f4'); LB=np.zeros((F.h,F.w),'f4')
    for i in range(len(k2)):
        if qa[i]<.15 or qb[i]<.15: continue
        cx,cy=(ua[i]+ub[i])/2,(va[i]+vb[i])/2
        if not(-20<cx<F.w+20 and -20<cy<F.h+20): continue
        ix,iy=int(cl(cx,0,F.w-1)),int(cl(cy,0,F.h-1))
        if F.T[iy,ix]<D[i]-.03: continue
        wpx=2*s_[i]*foc/D[i]; ln=np.hypot(ub[i]-ua[i],vb[i]-va[i]); I_=cl(B_[i]*min(1,wpx/1.3)*(.30+.70*min(1,6/(ln+1)))*1.0,0,1); th=1 if wpx<2 else 2
        im=L if th==1 else LB; t_=np.zeros((1,1)); cv2.line(im,(int(ua[i]*16),int(va[i]*16)),(int(ub[i]*16),int(vb[i]*16)),float(max(I_,im[iy,ix])),th,cv2.LINE_AA if im.dtype==np.uint8 else 8,4)
    m=cv2.GaussianBlur(L,(0,0),.62)*1.35+cv2.GaussianBlur(LB,(0,0),.95)*1.15; q=cv2.GaussianBlur(x,(0,0),40*F.w/1080); col=q*1.0+np.array([.62,.56,.46],'f4'); return x+(np.minimum(m,1.)*(1-.45*steam))[...,None]*(col-x*.4)*.60
# ---------- 10 빛줄기 ----------
LMP=np.array([[1.97,.68,.65],[1.96,-.68,.65]])
def ledglow(x,F,steam):
    """김이 캐리어의 청록 불빛에 물든다"""
    e=(F.E&F.m).astype('f4'); g=cv2.resize(e,(F.w//8,F.h//8),interpolation=cv2.INTER_AREA); k=F.w/1080; g=sum(cv2.GaussianBlur(g,(0,0),s*k/8)*a for s,a in((30,1.6),(90,2.6),(210,3.4))); g=cl(cv2.resize(g,(F.w,F.h)),0,1.); s=steam[...,None]; l=(x@np.array([.114,.587,.299],'f4'))[...,None]
    return x*(1-s*.75*g[...,None])+s*g[...,None]*(l*.9+.16)*Cy*1.05+(g*.05)[...,None]*Cy
def beams(x,f,F,e):
    st=3; d=rays(F.I,F.C,F.h,F.w,st).astype('f4'); T=F.T[st//2::st,st//2::st][:d.shape[0],:d.shape[1]]; tg=np.where(d[...,2]<-1e-4,-F.C[2]/np.minimum(d[...,2],-1e-4),1e9); T=np.minimum(T,tg); G=np.zeros(T.shape,'f4'); ax=np.array([1.,0,-.035]); ax/=np.linalg.norm(ax); R=7.5; S_=56
    pool=np.zeros((F.h,F.w),'f4'); D=rays(F.I,F.C,F.h,F.w).astype('f4'); tt=np.where(D[...,2]<-1e-4,-F.C[2]/np.minimum(D[...,2],-1e-4),1e9); gm=(tt<60)&(F.T>tt-.02); X=F.C[0]+D[...,0]*tt; Y=F.C[1]+D[...,1]*tt; rf=np.zeros((F.h,F.w),'f4')
    for (L,en) in zip(LMP,e):
        if en<=.01: continue
        o=F.C-L; b=d@o; t0=np.maximum(0,-b-R); t1=np.minimum(T,-b+R); dt=np.maximum(t1-t0,0)/S_; a=np.zeros_like(G)
        for i in range(S_):
            t=t0+dt*(i+.5); p=o+d*t[...,None]; xa=p@ax; r2=(p*p).sum(-1)-xa*xa; w=.085+.135*np.maximum(xa,0); a+=np.where(xa>0,np.exp(-r2/(w*w)*1.6)/(w*w+.02)*np.exp(-xa/2.6)*cl((7.-xa)/2.5)*sst(xa,0,.10),0)*dt
        G+=a*en*.062
        dx,dy=X-L[0],Y-L[1]; th=np.arctan2(dy,np.maximum(dx,.01)); pool+=np.where(gm&(dx>.2),np.exp(-(th/.25)**2)*sst(dx,.55,1.7)*np.exp(-np.maximum(dx,0)/4.2)*1.25,0)*en
        # 젖은 바닥에 비친 전조등: 거울 자리에서 아래로 길게 늘어진다
        u,v,q=prj(F.VP,np.array([[L[0],L[1],-L[2]]]),F.h,F.w)
        if q[0]>.3: r=np.linalg.norm(F.VP[1,:3])*F.h/2/q[0]*.10; yy,xx=np.mgrid[0:F.h,0:F.w].astype('f4'); r=min(r,60*F.w/1080); dy_=(yy-v[0])/r; rf+=np.where(gm,np.exp(-((xx-u[0])/(r*(.55+.10*np.abs(dy_))))**2)*np.where(dy_<0,np.exp(-(dy_/1.6)**2),np.exp(-(dy_/5.5)**1.4)),0)*en
    G=cl(cv2.resize(cv2.GaussianBlur(G,(0,0),1.5),(F.w,F.h),interpolation=cv2.INTER_CUBIC),0,1.6); l=x@np.array([.114,.587,.299],'f4'); G=G/(1+1.1*G); pool=pool/(1+.75*pool); sat=(1-cl((x@np.array([.114,.587,.299],'f4'))*1.3))[...,None]; hf=cl(1+(l-cv2.GaussianBlur(l,(0,0),5))*9,.45,1.8); rf=cv2.GaussianBlur(rf*hf,(0,0),1.5); pool=cv2.GaussianBlur(pool,(0,0),2)
    y=x+(pool[...,None]*(x*1.9+.035)*BUL)*sat+cl(rf,0,1.3)[...,None]*BUL*.55; return y+(G[...,None]*BUL)*(1-cl(y,0,1)*.75)
LJ=json.load(open(os.path.join(H,'lamp.json'))); LA={}
def lampamt(i,f):
    if f not in LA: LA[f]=lamp13.raw(i(f),f)
    return LA[f]
def run(rdimg,f):
    a=rdimg(f); F=Fr(f); x=a.astype('f4')/255; p=os.path.join(H,'smoke',f'{f:04d}.png'); steam=np.zeros((F.h,F.w),'f4')
    if os.path.exists(p): s=cv2.imdecode(np.fromfile(p,'u1'),-1); steam=cv2.GaussianBlur(s[...,3].astype('f4')/255,(0,0),6)
    x=door(x,f,F); oc=aomap(f)
    if not off('A'): g=cl(1-2.5*cv2.resize(oc,(F.w,F.h))*(1-cl(steam*3)),.26,1)[...,None]; em=cv2.GaussianBlur((F.E|(x.min(2)>.8)).astype('f4'),(0,0),4)[...,None]; x=x*(1-(1-g)*(1-cl(em)))
    if not off('R') and f<486: x=wet(x,f,F,oc,steam)
    if not off('P'): x=splash(x,f,F,steam)
    if not off('V'):
        if f<124: x=ledglow(x,F,steam)
        if f>=486:
            c=[c_ for c_ in(486,503,521) if c_<=f][-1]; n=[k for k in range(f-2,f+3) if 486<=k<=604 and [c_ for c_ in(486,503,521) if c_<=k][-1]==c]; Q=[]
            for k in n:
                try: Q.append(lampamt(rdimg,k))
                except Exception: pass
            S0=lampamt(rdimg,f); e=[q[3] for q in LJ[str(f)]]; e=[cl(v/160) for v in e]; x=beams(cl(x,0,1.4),f,F,e); x=lamp13.lamp((cl(x)*255).round().astype('u1'),f,[(*S0[j][:3],np.mean([q[j][3] for q in Q]),S0[j][4]) for j in range(2)]).astype('f4')/255
    return (cl(x)*255).round().astype('u1')
if __name__=='__main__':
    i,o,k,n=_a[1],_a[2],int(_a[3]),int(_a[4]); os.makedirs(o,exist_ok=True); L=list(eval(_a[5])) if len(_a)>5 else sorted(int(os.path.basename(p)[:4]) for p in glob.glob(i+'/*.png')); B=-(-len(L)//n); C_={}
    def rdimg(f):
        if f not in C_:
            for q in [q for q in C_ if abs(q-f)>4]: del C_[q]
            C_[f]=cv2.imdecode(np.fromfile(f'{i}/{f:04d}.png','u1'),1); assert C_[f] is not None
        return C_[f]
    for f in L[k*B:(k+1)*B]: cv2.imencode('.png',run(rdimg,f))[1].tofile(f'{o}/{f:04d}.png')

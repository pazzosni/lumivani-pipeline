# -*- coding: utf-8 -*-
"""사진으로 바꾼 장(열쇠)을 3D 부품 표면에 붙여 모든 장으로 옮긴다. numpy, opencv 만 쓴다.
python comp12.py align            열쇠 후보를 렌더에 맞추고 제일 나은 것을 고른다 -> keyok/F.npy, 열쇠점검.jpg
python comp12.py run 폴더 장목록 k n   합성"""
import sys,os,glob,json,struct,zlib,numpy as np,cv2
H=os.path.dirname(os.path.abspath(__file__)); J=lambda *a:os.path.join(H,*a)
def rd(p): return cv2.imdecode(np.fromfile(p,'u1'),cv2.IMREAD_UNCHANGED)
def wr(p,a): cv2.imencode(os.path.splitext(p)[1],a)[1].tofile(p)
def exr(p):
    b=open(p,'rb').read(); fl=struct.unpack_from('<I',b,4)[0]; multi=bool(fl&0x1000); i=8; parts=[]
    def s(i): j=b.index(b'\0',i); return b[i:j].decode(),j+1
    while True:
        h={}
        while b[i]!=0: n,i=s(i); t,i=s(i); z=struct.unpack_from('<i',b,i)[0]; h[n]=b[i+4:i+4+z]; i+=4+z
        i+=1; parts.append(h)
        if not multi: break
        if b[i]==0: i+=1; break
    out={}; PT=[]
    for h in parts:
        c=h['channels']; k=0; ch=[]
        while c[k]!=0: j=c.index(b'\0',k); ch.append((c[k:j].decode(),struct.unpack_from('<i',c,j+1)[0])); k=j+17
        x0,y0,x1,y1=struct.unpack('<4i',h['dataWindow']); cp=h['compression'][0]; L={0:1,2:1,3:16}[cp]; W,Hh=x1-x0+1,y1-y0+1; nb=(Hh+L-1)//L; PT.append((ch,cp,L,W,Hh,y0,nb))
        for n,t in ch: out[n]=np.zeros((Hh,W),{1:'<f2',2:'<f4',0:'<u4'}[t])
    tb=[]
    for q in PT: tb.append(struct.unpack_from('<%dQ'%q[6],b,i)); i+=8*q[6]
    for (ch,cp,L,W,Hh,y0,nb),of in zip(PT,tb):
        for o in of:
            if multi: o+=4
            y,z=struct.unpack_from('<ii',b,o); y-=y0; r=b[o+8:o+8+z]; n_=min(L,Hh-y); raw=n_*W*sum({1:2,2:4,0:4}[t] for _,t in ch)
            if cp and z<raw:
                a=np.frombuffer(zlib.decompress(r),'u1').astype('i4'); a[1:]-=128; a=(np.cumsum(a)&255).astype('u1'); m=(len(a)+1)//2; u=np.empty(len(a),'u1'); u[::2]=a[:m]; u[1::2]=a[m:]; r=u.tobytes()
            k=0
            for l in range(n_):
                for n,t in ch: d={1:'<f2',2:'<f4',0:'<u4'}[t]; out[n][y+l]=np.frombuffer(r,d,W,k); k+=W*int(d[2])
    return out
RIM=None
def ps(f,d="ps"):
    c={k.split('.',1)[-1]:v for k,v in exr(J(d,f"{f:04d}.exr")).items()}; z=np.load(J(d,f"{f:04d}.npz")); r=c["oid.X"]; oid=np.rint(np.nan_to_num(r)).astype(int); oid[(np.abs(r-oid)>.01)|(oid>len(z["M"]))|(oid<0)]=0
    loc=np.stack([c["loc."+x] if "loc."+x in c else c["loc."+y] for x,y in(("R","X"),("G","Y"),("B","Z"))],-1).astype('f4'); Z=c["Depth.Z"] if "Depth.Z" in c else c["Depth.V"]
    oid[Z>1e9]=0                                          # 깊이가 없는 곳(배경)에 남은 부품 번호는 버린다
    emi=c["emi.X"]>.5; m=oid>0; o=oid[m]; wz=np.einsum('nj,nj->n',z["M"][o-1][:,2,:3],loc[m])+z["M"][o-1][:,2,3]; o[wz<-.003]=0; oid[m]=o      # 바닥(높이 0) 아래에 묻힌 곳은 화면에 안 보이므로 뺀다
    global RIM
    if RIM is None: RIM=np.array([False]+[n.split(".")[0]=="rim" for n in open(J("ps","names.txt")).read().split("\n")])
    rg=cv2.dilate((emi&RIM[oid]).astype("u1"),np.ones((9,9)))>0; emi&=~RIM[oid]                                        # 바퀴 림의 청록 띠도 사진으로 덮는다
    return dict(loc=loc,oid=oid,z=Z,emi=emi,rg=rg,**{k:z[k] for k in z.files})
def scr(M,VP,o,l,w,h):
    W=np.einsum('nij,nj->ni',M[o-1][:,:3],np.c_[l,np.ones(len(l),'f4')]); q=np.c_[W,np.ones(len(W))]@VP.T; return (q[:,0]/q[:,3]*.5+.5)*w-.5,(.5-q[:,1]/q[:,3]*.5)*h-.5,q[:,3]
def uvmap(a,k,px=1.6):
    h,w=a["oid"].shape; m=a["oid"]>0; ys,xs=np.where(m); o=a["oid"][m]; l=a["loc"][m]; u,v,q=scr(k["M"],k["VP"],o,l,w,h); ui,vi=np.rint(np.clip(u,-9,w+9)).astype(int),np.rint(np.clip(v,-9,h+9)).astype(int); ok=(q>.05)&(ui>=0)&(ui<w)&(vi>=0)&(vi<h)&~k["hid"][o-1]
    j=np.where(ok)[0]; best=np.full(len(o),1e9)
    for dy in(-1,0,1):
        for dx in(-1,0,1): y,x=np.clip(vi[j]+dy,0,h-1),np.clip(ui[j]+dx,0,w-1); best[j]=np.minimum(best[j],np.where(k["oid"][y,x]==o[j],np.linalg.norm(k["loc"][y,x]-l[j],axis=1),1e9))
    sc=np.linalg.norm(k["M"][o-1][:,:3,0],axis=1); fpx=abs(k["VP"][:2,:3]).max()*h/2/np.maximum(q,.05)              # 1 단위가 화면에서 몇 점인지(대략)
    vis=ok&(best*sc*fpx<px*2.2); U=np.full((h,w,2),-9,'f4'); U[ys,xs,0]=u; U[ys,xs,1]=v; V=np.zeros((h,w),'f4'); V[ys,xs]=vis
    gx=np.diff(U,axis=1,append=U[:,-1:]); gy=np.diff(U,axis=0,append=U[-1:]); det=np.abs(gx[...,0]*gy[...,1]-gx[...,1]*gy[...,0]).clip(0,4); det=cv2.medianBlur(det.astype('f4'),5); V*=((det-.08)/.35).clip(0,1); return U,V
def edge(x,s): g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY); g=cv2.createCLAHE(3,(8,8)).apply(g); return cv2.GaussianBlur(cv2.magnitude(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1)),(0,0),s)
def sift(q,r):                                            # 특징점으로 대강의 자리를 먼저 잡는다
    f=cv2.SIFT_create(4000); a,b=f.detectAndCompute(cv2.cvtColor(r,cv2.COLOR_BGR2GRAY),None),f.detectAndCompute(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY),None)
    if a[1] is None or b[1] is None: return None
    g=[x for x,y in cv2.BFMatcher().knnMatch(a[1],b[1],k=2) if x.distance<.8*y.distance]
    if len(g)<12: return None
    M,_=cv2.estimateAffine2D(np.float32([a[0][x.queryIdx].pt for x in g]),np.float32([b[0][x.trainIdx].pt for x in g]),ransacReprojThreshold=6); return None if M is None else M.astype('f4')
def align(q,r,mx=5,ss=(8,4,2),ini=False):
    h0,w0=r.shape[:2]; h,w=960,540; q=q[...,:3]; R=cv2.resize(r[...,:3],(w,h),interpolation=cv2.INTER_AREA); Q=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA); M=np.eye(2,3,dtype='f4')
    if ini:
        t=sift(Q,R)
        if t is not None: M=t
    for s in ss:
        try: _,M=cv2.findTransformECC(edge(R,s),edge(Q,s),M,cv2.MOTION_AFFINE,(3,200,1e-6),None,5)
        except cv2.error: pass
    Y,X=np.mgrid[0:h,0:w].astype('f4'); g=lambda x:cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)); Q1=cv2.warpAffine(Q,M,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); a,b=g(R),g(Q1); f,bk=d.calc(a,b,None),d.calc(b,a,None); cf=np.linalg.norm(f+cv2.remap(bk,X+f[...,0],Y+f[...,1],cv2.INTER_LINEAR),axis=-1); wt=((cf<1)&(np.linalg.norm(f,axis=-1)<mx)).astype('f4')*(edge(R,1.5)/200).clip(0,1)+1e-4; G=lambda x:cv2.GaussianBlur(x,(0,0),14)
    f=np.dstack([G(f[...,i]*wt)/G(wt+2e-3) for i in(0,1)]); x,y=X+f[...,0],Y+f[...,1]; mx_,my_=M[0,0]*x+M[0,1]*y+M[0,2],M[1,0]*x+M[1,1]*y+M[1,2]
    mx_,my_=[(cv2.resize(t,(w0,h0),interpolation=cv2.INTER_CUBIC)+.5)*s-.5 for t,s in((mx_,q.shape[1]/w),(my_,q.shape[0]/h))]
    o=cv2.remap(q,mx_,my_,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); e1,e2=edge(R,1.5),edge(cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA),1.5); c=(e1-e1.mean())*(e2-e2.mean()); L=lambda x:cv2.GaussianBlur(x,(0,0),12)
    return o,cv2.resize(L(c)/np.sqrt(L((e1-e1.mean())**2)*L((e2-e2.mean())**2)+1),(w0,h0)),M
def lut(r,q,m): p=np.linspace(0,1,64); return np.stack([np.clip(np.interp(np.arange(256),np.quantile(r[...,i][m],p)+np.arange(64)*1e-3,np.quantile(q[...,i][m],p)),0,255) for i in range(3)],-1).astype('f4')
ap=lambda b,L:np.dstack([np.interp(b[...,i].astype('f4'),np.arange(256),L[:,i]) for i in range(3)]).astype('f4')
def feather(m,s): return np.clip(cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),s)*2-1,0,1)
F0=[0,33,74,124,202,252,309,358,411,486,503,521,605]; cutof=lambda f:max(i for i in range(12) if f>=F0[i])
def do_align():
    os.makedirs(J("keyok"),exist_ok=True); L={}; rep=[]
    FS=sorted(int(os.path.basename(p)[:4]) for p in glob.glob(J("key","*.png"))); from concurrent.futures import ThreadPoolExecutor
    def one(f):
        r=rd(J("key",f"{f:04d}.png"))[...,:3]; a=ps(f); m=(a["oid"]>0)&~a["emi"]; best=None
        for c in sorted(glob.glob(J("그림12",f"k{f:03d}_*.png"))):
            ts=[]
            for ss,ini in(((8,4,2),False),((4,2),False),((2,),False),((2,),True),((),True)):  # 시작점을 바꿔 가며, 같은 점수로 제일 나은 것
                o,q,M=align(rd(c),r,ss=ss,ini=ini); s=float(q[m].mean()); s-=.15*float((q[m]<.35).mean()); ts.append((s,o,q,M))
            s,o,q,M=max(ts,key=lambda t:t[0])
            print(f,os.path.basename(c),"맞음 %.3f"%s,"밀림",M[:,2].round(1),flush=True)
            if best is None or s>best[0]: best=(s,o,q,os.path.basename(c))
        if best is None: print("없음",f); return
        s,o,q,n=best; L[f]=dict(file=n,score=s,use=s>.5,mean=o[m].mean(0).tolist(),rmean=r[m].mean(0).tolist()); wr(J("keyok",f"{f:04d}.png"),np.dstack([o,(np.clip((q-.2)/.35,0,1)*255).astype('u1')])); z=lambda x:cv2.resize(x,(216,384),interpolation=cv2.INTER_AREA); t=np.vstack([z(r),z(o)]); cv2.putText(t,f"{f} {s:.2f}",(4,20),0,.6,(0,0,255),2); RP[f]=t
    RP={}
    with ThreadPoolExecutor(6) as ex: list(ex.map(one,FS))
    L=dict(sorted(L.items())); rep=[RP[f] for f in sorted(RP)]
    for i in range(12):                                   # 같은 컷 안의 색을 고르게
        ks=[k for k in L if cutof(k)==i and L[k]["use"]]
        if ks:
            d=np.median([np.array(L[k]["mean"])-L[k]["rmean"] for k in ks],0)
            for k in ks: L[k]["shift"]=(np.array(L[k]["rmean"])+d-L[k]["mean"]).clip(-14,14).tolist()
    json.dump(L,open(J("keyok","고른열쇠.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1); rep+=[rep[0]*0]*((-len(rep))%14); wr(J("열쇠점검.jpg"),np.vstack([np.hstack(rep[i:i+14]) for i in range(0,len(rep),14)]))
def neu(x,oid,rg=None):                                           # 바퀴 림·살의 청록 빛을 회색으로
    global WHL
    if WHL is None: WHL=np.array([False]+[n.split('.')[0] in('rim','spo','nut') for n in open(J('ps','names.txt')).read().split('\n')])
    m=WHL[oid]; x=x.copy(); x[m]=x[m].min(1,keepdims=True)
    if rg is not None: g=m&rg; x[g]=np.minimum(x[g],26)       # 빛나던 고리 자리는 어두운 림 색으로
    return x
WHL=None
# 사진에서 쓰지 않을 부품. 443: 주황으로 물든 문, 411: 흙이 사라진 타이어, 410: 앞창이 생겨 버린 자리의 옛 뼈대·의자, 464~474: 하늘빛으로 물든 앞창, 474: 붉게 물든 앞쪽 몸체
NO={308:("cln",),321:("cln",),443:("door","fender","quarter","sill","scoop","mirrorL"),411:("tyr",),410:("stb7","crs","sth","frm","rad","spl","tyr","spn"),453:("glass",),464:("glass","lampL"),474:("glass","corner","intake","nose","hood","fender","door","sill","lampL","grille","mirrorL")}
DROP={485}                                                # 앞바퀴 위에 어두운 얼룩과 붉은 기운이 생기는 사진
NMS=None
def noq(k,oid):
    global NMS
    if NMS is None: NMS=['-']+open(J('ps','names.txt')).read().split('\n')
    return np.array([(k in NO and n.startswith(NO[k])) or (411<=k<=485 and n in("cln","cln.001")) for n in NMS])[oid]
class Cut:
    def __init__(s,i):
        L={int(k):v for k,v in json.load(open(J("keyok","고른열쇠.json"),encoding="utf-8")).items()}; s.ks=[k for k in sorted(L) if cutof(k)==i and L[k]["use"] and k not in DROP]; s.P,s.K,s.Q,s.D={},{},{},{}; R_,Q_=[],[]
        for k in s.ks:
            a=ps(k,'ps_old'); x=rd(J("keyok",f"{k:04d}.png")); o=np.clip(x[...,:3].astype('f4')+np.array(L[k]["shift"],'f4'),0,255); o=neu(o,a["oid"],a["rg"]); no=noq(k,a["oid"]); s.P[k],s.K[k],s.Q[k]=a,o,x[...,3].astype('f4')/255*~no; m=(a["oid"]>0)&~a["emi"]&~no; r=rd(J("key",f"{k:04d}.png"))[...,:3]; R_.append(r[m][::7]); Q_.append(o[m][::7])
        if not s.ks: return
        R_,Q_=np.concatenate(R_)[None],np.concatenate(Q_)[None]; s.L=lut(R_,Q_,np.ones(R_.shape[:2],bool)); n=len(s.P[s.ks[0]]["M"]); S=np.zeros((n+1,3)); C=np.zeros(n+1)
        for k in s.ks:                                    # 부품마다의 색 차이
            r=ap(neu(rd(J("key",f"{k:04d}.png"))[...,:3],s.P[k]["oid"],s.P[k]["rg"]),s.L); d=(s.K[k]-r)*s.Q[k][...,None]; o=s.P[k]["oid"].ravel(); C+=np.bincount(o,s.Q[k].ravel(),n+1); S+=np.stack([np.bincount(o,d[...,c].ravel(),n+1) for c in range(3)],-1)
        s.D=(S/(C+400)[:,None]).clip(-45,45).astype('f4'); s.D[0]=0
def comp(f,base,ct,smoke=None):
    h,w=base.shape[:2]; k_=w/1080; a=ps(f); b0=base
    if smoke is not None:                                 # 김: 알갱이 잡음을 펴고, 부품 색을 만들 때는 김을 걷어낸 바탕을 쓴다
        s=smoke.astype('f4'); sm=cv2.GaussianBlur(np.dstack([(s[...,:3]/255)**2.2*s[...,3:]/255,s[...,3]/255]),(0,0),6*k_); b0=(((base/255.)**2.2-sm[...,:3])/(1-sm[...,3:]).clip(.15,1)).clip(0,1).astype('f4')**(1/2.2)*255;   # 빛 세기(감마 푼 값)로 빼야 뿌연 얼룩이 남지 않는다
        sm=sm[...,3:].clip(0,1)
    part=(a["oid"]>0)&~a["emi"]; B=ap(neu(b0,a["oid"]),ct.L)+ct.D[a["oid"]]; num=np.zeros_like(B); den=np.zeros((h,w),'f4'); rem=np.ones((h,w),'f4')
    for k in ct.ks:
        U,V=uvmap(a,ct.P[k]); W=cv2.remap(ct.K[k],U[...,0],U[...,1],cv2.INTER_CUBIC); q=cv2.remap(ct.Q[k],U[...,0],U[...,1],cv2.INTER_LINEAR); e=cv2.remap((ct.P[k]["emi"]|(ct.P[k]["oid"]==0)).astype('f4'),U[...,0],U[...,1],cv2.INTER_LINEAR); v=feather(V,5*k_)*q*(e<.02); t=1/(1+(abs(f-k)/5.)**2)**2; num+=W*(v*t)[...,None]; den+=v*t; rem*=1-v
    c=(1-rem)[...,None]; o=B*(1-c)+num/np.maximum(den,1e-6)[...,None]*c; o=np.clip(o,0,255)
    A=part.astype('f4'); mo=a["oid"]>0; ys,xs=np.where(mo); d=np.zeros((h,w,2),'f4')
    if len(ys):
        O,l=a["oid"][mo],a["loc"][mo]; p0=scr(a["Ma"],a["VPa"],O,l,w,h); p1=scr(a["Mb"],a["VPb"],O,l,w,h); d[ys,xs,0]=(p1[0]-p0[0]).clip(-160,160); d[ys,xs,1]=(p1[1]-p0[1]).clip(-160,160)
        v=np.linalg.norm(d,axis=-1); d*=np.minimum(1,48*k_/np.maximum(v,1e-6))[...,None]      # 너무 빠른 부품이 한두 장 유리처럼 비치지 않게 흐림 길이를 줄인다
    L=np.dstack([o*A[...,None],A])
    co=(cv2.GaussianBlur(np.where(part,np.minimum(a["z"],1e3),0).astype('f4'),(0,0),4*k_)/np.maximum(cv2.GaussianBlur(A,(0,0),4*k_),1e-12)); fo,le=float(a["foc"]),float(a["lens"]); coc=(le*le/float(a["fn"])*np.abs(co-fo)/(np.maximum(co,.05)*np.maximum(fo*1000-le,1))/24*h/3.6)*(co>0); coc=cv2.GaussianBlur(cv2.dilate(coc.astype('f4'),np.ones((5,5))),(0,0),4*k_).clip(0,14*k_)      # 초점 밖 흐림
    lv=[0,1.2*k_,3*k_,6*k_,12*k_]; G=[L]+[cv2.GaussianBlur(L,(0,0),s) for s in lv[1:]]; L2=np.zeros_like(L); x=np.interp(coc,lv,range(5))
    for i in range(5): L2+=G[i]*np.clip(1-np.abs(x-i),0,1)[...,None].astype('f4')
    sp=np.linalg.norm(d,axis=-1); mv=np.percentile(sp[mo],99.5) if len(ys) else 0
    if mv>.8:                                             # 움직임 흐림
        r=int(min(60*k_,mv/2))|1; q=max(1,w//270); s1=cv2.resize(sp,(w//q,h//q),interpolation=cv2.INTER_AREA); D=cv2.resize(d,(w//q,h//q),interpolation=cv2.INTER_NEAREST); E=D.copy(); z=np.linalg.norm(D,axis=-1)
        for _ in range(max(1,r//q)):                      # 가장자리 밖으로 움직임을 넓힌다
            for sy,sx in((0,1),(0,-1),(1,0),(-1,0)): t=np.roll(E,(sy,sx),(0,1)); y=np.roll(z,(sy,sx),(0,1)); g=(z<.01)&(y>z); E[g]=t[g]; z=np.where(g,y,z)
        E=cv2.resize(cv2.GaussianBlur(E,(0,0),1),(w,h),interpolation=cv2.INTER_LINEAR); E[mo]=d[mo]; Y,X=np.mgrid[0:h,0:w].astype('f4'); N=int(np.clip(mv/2.5,5,31)); S=np.zeros_like(L2)
        for t in np.linspace(-.5,.5,N).tolist(): S+=cv2.remap(L2,X-t*E[...,0],Y-t*E[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        L2=S/N
    else: L2=np.dstack([cv2.GaussianBlur(L2[...,i],(0,0),.6) for i in range(4)])
    al=L2[...,3:].clip(0,1); r=base*(1-al)+L2[...,:3]
    if smoke is not None: sa=sm**.7*al; r=r*(1-sa)+base*sa      # 연기 층 대신, 이미 김이 들어 있고 잡음이 없는 바탕을 짙기만큼 섞는다
    return np.clip(r,0,255).round().astype('u1')
if __name__=="__main__":
    if sys.argv[1]=="align": do_align()
    else:
        out=J(sys.argv[2]); os.makedirs(out,exist_ok=True); ci,ct=-1,None
        for f in eval(sys.argv[3])[int(sys.argv[4])::int(sys.argv[5])]:
            p=os.path.join(out,f"{f:04d}.png"); b=rd(J("hd11",f"{f:04d}.png"))[...,:3]
            if os.path.exists(p): continue
            if cutof(f)!=ci: ci=cutof(f); ct=Cut(ci)
            sp=J("smoke",f"{f:04d}.png"); wr(p,comp(f,b,ct,rd(sp) if os.path.exists(sp) else None) if ct.ks else b); print("합성",f,flush=True)

"""틈 그늘(용어 4)과 문짝 색 다듬기. 깊이 값으로 부품이 맞닿은 틈·겹친 자리·땅에 닿은 자리를 찾아 어둡게 한다. hd12 다음, lamp13 앞.
python ao13.py 입력폴더 출력폴더 k n [장목록]   OFF=A 면 그늘 없이(문짝 색만)"""
import sys,os,glob,re,cv2,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); _a=sys.argv; s=open(os.path.join(H,'comp12.py'),encoding='utf-8').read()
sys.argv=['comp12.py']; i=s.index('RIM=None'); exec(compile(s[:i],'comp12_head','exec')); sys.argv=_a; cv2.setNumThreads(1)
_d=s.index('def scr('); exec(compile(s[_d:s.index('def uvmap(')],'scr','exec'))
NM=['-']+open(os.path.join(H,'ps','names.txt')).read().split('\n'); DOOR=np.array([n.split('.')[0]=='cln' for n in NM])
rg=np.random.default_rng(3); N=20; an=np.arange(N)*2.39996; rr=np.sqrt((np.arange(N)+.5)/N)
SKIN=np.array([bool(re.search(r'_\d+_0$',n)) for n in NM])   # 사진을 입힌 차 겉판(hood_47_0 등)에는 그늘을 넣지 않는다
def rd(f):
    c={k.split('.',1)[-1]:v for k,v in exr(os.path.join(H,'ps',f'{f:04d}.exr')).items()}; return c['Depth.Z'] if 'Depth.Z' in c else c['Depth.V'],np.rint(np.nan_to_num(c['oid.X'])).astype(int),c['emi.X']>.5,np.stack([c['loc.'+x] if 'loc.'+x in c else c['loc.'+y] for x,y in(('R','X'),('G','Y'),('B','Z'))],-1).astype('f4')
CUT=(33,74,124,202,252,309,358,411,486,503,521,605)
def still(O,L,f):
    """한 장 사이에 많이 움직이는 부품은 그늘을 줄인다(움직임 흐림 위에 또렷한 그늘이 찍히지 않게)"""
    g=f+1 if f+1 not in CUT else f-1; p=os.path.join(H,'ps','%04d.npz'); o=O[::4,::4]; h,w=o.shape; r=np.ones((h,w),'f4')
    if not os.path.exists(p%g): return r
    A,B=np.load(p%f),np.load(p%g); m=(o>0)&(o<=min(len(A['M']),len(B['M']))); l=L[::4,::4][m]; u0,v0,_=scr(A['M'],A['VP'],o[m],l,w*4,h*4); u1,v1,_=scr(B['M'],B['VP'],o[m],l,w*4,h*4); r[m]=np.clip(1.25-np.hypot(u1-u0,v1-v0)/26,0,1); return cv2.GaussianBlur(cv2.erode(np.nan_to_num(r),np.ones((3,3))),(0,0),2)
def ao(Z,R):
    """R(미터) 안에 앞을 막는 면이 얼마나 있는지. 면의 기울기는 빼고 본다"""
    h,w=Z.shape; z=np.where(Z>1e4,1e4,Z).astype('f4'); F=1.25*h; r=np.clip(R*F/np.maximum(z,.3),2,90); gx=cv2.medianBlur(np.gradient(1/z,axis=1).astype('f4'),5); gy=cv2.medianBlur(np.gradient(1/z,axis=0).astype('f4'),5); yy,xx=np.mgrid[0:h,0:w].astype('f4'); o=np.zeros((h,w),'f4')
    for a,q in zip(an,rr):
        dx,dy=np.cos(a)*q*r,np.sin(a)*q*r; s=cv2.remap(z,(xx+dx).astype("f4"),(yy+dy).astype("f4"),cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); pl=1/np.maximum(1/z+gx*dx+gy*dy,1e-5); d=(pl-s)/R        # 평면보다 얼마나 앞에 있나
        o+=np.clip((d-.06)/.35,0,1)*np.clip((3.2-d)/1.6,0,1)
    return o/N*(z<9e3)
MEM={}
def omap(f):
    if f not in MEM:
        for q in [q for q in MEM if abs(q-f)>2]: del MEM[q]
        Z,O,E,LC=rd(f); h,w=Z.shape; z=cv2.resize(Z,(w//2,h//2),interpolation=cv2.INTER_NEAREST); o=np.maximum(ao(z,.09)*1.0,ao(z,.32)*.9)
        sk=cv2.dilate(SKIN[np.clip(O[::2,::2],0,len(NM)-1)].astype('u1'),np.ones((5,5)))>0
        o=np.where(sk,0,np.clip(o-.05,0,1)); o=cv2.bilateralFilter(o.astype('f4'),9,.25,4)
        MEM[f]=(cv2.GaussianBlur(o,(0,0),1.2)*cv2.resize(still(O,LC,f),(w//2,h//2))).astype('f4')
    return MEM[f]
def fix(a,f,k=1.):
    Z,O,E,LC=rd(f); h,w=Z.shape; x=a.astype('f4')/255
    d=cv2.GaussianBlur((DOOR[np.clip(O,0,len(NM)-1)]&(Z<1e9)).astype('f4'),(0,0),2.2)[...,None]
    if 270<=f<=357 and d.max()>.1:                          # 노을이 비친 줄무늬가 나뭇결처럼 보이지 않게: 붉은 기를 빼고 결을 편다
        l=(x@np.array([.114,.587,.299],'f4'))[...,None]; sm=cv2.GaussianBlur(l*d,(0,0),16)[...,None]/np.maximum(cv2.GaussianBlur(d,(0,0),16)[...,None],.05); l2=sm+(l-sm)*.55; y=l2*np.array([1.10,1.,.93],'f4')+(x-l)*.16; x=x*(1-d)+y*d
    if 'A' not in os.environ.get('OFF',''):
        c=[q for q in (0,)+CUT if q<=f][-1]; S_=0; W_=0
        for g_,wt in((f-1,.25),(f,.5),(f+1,.25)):
            if g_<33 or g_>604 or [q for q in (0,)+CUT if q<=g_][-1]!=c or not os.path.exists(os.path.join(H,'ps','%04d.exr'%g_)): continue
            S_=S_+omap(g_)*wt; W_+=wt
        g=np.clip(1-2.*k*cv2.resize(S_/W_,(w,h)),.2,1)[...,None]
        em=cv2.GaussianBlur((E|(x.min(2)>.8)).astype('f4'),(0,0),4)[...,None]; x=x*(1-(1-g)*(1-em.clip(0,1)))
    return (x*255).clip(0,255).round().astype('u1')
if __name__=='__main__':
    i,o,k,n=_a[1],_a[2],int(_a[3]),int(_a[4]); os.makedirs(o,exist_ok=True); L=eval(_a[5]) if len(_a)>5 else sorted(int(os.path.basename(p)[:4]) for p in glob.glob(i+'/*.png'))
    L=list(L); B=-(-len(L)//n)
    for f in L[k*B:(k+1)*B]:
        a=cv2.imdecode(np.fromfile(f'{i}/{f:04d}.png','u1'),1); cv2.imencode('.png',fix(a,f))[1].tofile(f'{o}/{f:04d}.png')

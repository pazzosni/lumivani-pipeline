# 사진 밖 바닥 그림(GND8.png) 만들기: 사진에 보이는 도로·연석·보도블록을 제 방향으로 이어 그린다
exec(open('/tmp/pj/film8.py').read().split('fix_bg()\n# ----')[0].replace('os.path.abspath(__file__)','"/tmp/pj/film8.py"'))
import cv2
bg=cv2.imread(HERE+'/BG.png'); o,d,e=gframe(); w0,w1,a0,a1,s=G8; fw=np.array(F); rng=np.random.default_rng(3)
aa=a0+(np.arange(int((a1-a0)*s))+.5)/s; ww=w0+(np.arange(int((w1-w0)*s))+.5)/s; A,Q=np.meshgrid(aa,ww); A=A.astype(np.float32); Q=Q.astype(np.float32)
def samp(q_,a_):
    Y=o+q_.reshape(-1,1)*e+a_.reshape(-1,1)*d; p,_=proj(cam,Y); p=np.nan_to_num(p); ok=((Y-cam[1:4])@fw>.8)&(p[:,0]>5)&(p[:,0]<W-6)&(p[:,1]<H-7)&(p[:,1]>774)
    m=p.reshape(q_.shape+(2,)).astype(np.float32); return cv2.remap(bg,m[...,0],m[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),ok.reshape(q_.shape)
ph,ok=samp(Q,A)
tri=lambda x,L:L-abs(x%(2*L)-L)
# 도로와 왼쪽 연석·보도: 선이 뻗은 기울기를 따라 사진 안으로 들어온다
q0=Q.copy(); sl=lambda q:np.interp(q,[-9,-5,-2.7,-1],[.284,.284,.117,0]); en=lambda q:np.interp(q,[-9,-7,-2,-.8,.4],[10.4,10.4,1.4,-.75,-1.45])
for _ in range(30): q0=.5*q0+.5*(Q-sl(q0)*(A-en(q0)))
q0r=q0.copy(); q0=np.where(q0<-6.6,-5.6-tri(q0+5.6,1.),q0)
t=A-en(q0); left=t<0; Ls=np.interp(q0,[-7,-5.6,-5.3,-3,-1.2,-.3,.4],[.8,1.1,2.2,3.,3.5,3.,2.]); ex=np.interp(q0,[-1.2,-.8,-.4,0,.4],[12.5,10,7.4,4.8,2.3])
as_=np.where(left,en(q0)+tri(-t,Ls),np.where((q0>-1.2)&(A>ex),ex-tri(A-ex,Ls),A)); tt=as_-en(q0); road,_=samp((q0+sl(q0)*tt).astype(np.float32),as_.astype(np.float32))
# 오른쪽 보도블록: 사진 속 콘크리트 결을 그대로 닮은 새 결 + 같은 간격의 줄눈
P,_=samp(*[x.astype(np.float32) for x in np.meshgrid(.40+np.arange(int(.27*s))/s,-.72+np.arange(int(1.2*s))/s,indexing='ij')]); P=P.astype(np.float32); mu=P.mean((0,1)); R=P-cv2.GaussianBlur(P,(0,0),14); R*=np.outer(np.hanning(R.shape[0]),np.hanning(R.shape[1]))[...,None]
N=rng.standard_normal(Q.shape).astype(np.float32); tex=np.stack([cv2.filter2D(N,-1,R[...,c]) for c in range(3)],2); sd=(P-cv2.GaussianBlur(P,(0,0),14)).std((0,1)); tex*=sd/tex.std((0,1))
lo=cv2.resize(rng.standard_normal((int((w1-w0)*3),int((a1-a0)*3))).astype(np.float32),Q.shape[::-1],interpolation=cv2.INTER_CUBIC)*1.6; print('mu',mu,'sd',sd)
SW,SL=1.25,1.90; r=np.floor((Q-.34)/SW).astype(int); c=np.floor((A+.84)/SL).astype(int); tone=rng.normal(0,2.2,(40,60)); slab=mu+tex+(lo+tone[r%40,c%60])[...,None]
jw=abs((Q-.34+SW/2)%SW-SW/2); ja=abs((A+.84+SL/2)%SL-SL/2); j=np.maximum(np.exp(-(jw/.007)**2),np.exp(-(ja/.007)**2)); slab=slab*(1-.52*j[...,None])
L2,_=samp(*[x.astype(np.float32) for x in np.meshgrid(np.arange(-5.9,-5.5,.02),np.arange(9.2,10.2,.02),indexing='ij')]); mL=np.median(L2.reshape(-1,3),0); print('mL',mL)   # 왼쪽 보도도 같은 결로
qs=(Q+5.35-.284*(A-8.4))*.962; ac=(A+.284*Q)*.962; j2=np.maximum(np.exp(-(abs((qs+SW/2)%SW-SW/2)/.008)**2),np.exp(-(abs((ac+SL/2)%SL-SL/2)/.008)**2)); sL=(mL+tex*.8+lo[...,None])*(1-.35*j2[...,None])
kl=np.clip((-5.32-q0r)/.06,0,1)[...,None]*(A<13)[...,None]; road=road*(1-kl)+sL*kl
out=np.where((Q>.355)[...,None],slab,road.astype(np.float32))
D=cv2.distanceTransform(ok.astype(np.uint8),cv2.DIST_L2,5)/s; k=np.clip((D-.02)/.16,0,1)[...,None]; k=k*k*(3-2*k); out=out*(1-k)+ph*k; al=np.clip(1-(D-.20)/.10,0,1)
cv2.imwrite(HERE+'/GND8.png',np.dstack([np.clip(out,0,255),al*255]).astype(np.uint8)); v=np.clip(out,0,255).astype(np.uint8); cv2.imwrite('/tmp/pj/z.jpg',cv2.resize(v,None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))

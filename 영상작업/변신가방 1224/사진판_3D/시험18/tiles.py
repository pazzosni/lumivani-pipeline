"""사진 판을 다시 드로어처럼 밀려 나오는 작은 판으로 나누고, 판 번호 그림(ids.png)을 3배 크기로 만든다"""
from panels import *
G=3; FX=((lab>0).astype(np.uint8))
# 문 위쪽이 멀리 튀지 않게 점 추가
Q["door"][1].append("kt")
def up(m): return cv2.resize(m.astype(np.float32),None,fx=G,fy=G,interpolation=cv2.INTER_CUBIC)
sc=np.full((H*G,W*G),.5,np.float32); L3=np.zeros((H*G,W*G),np.uint8)
for i,k in enumerate(N):
    b=cv2.GaussianBlur(up(lab==i+1),(0,0),1.6); w=b>sc; L3[w]=i+1; sc=np.maximum(sc,b)
u3=cv2.GaussianBlur(up(lab>0),(0,0),1.6)>.5
d,li=cv2.distanceTransformWithLabels((L3==0).astype(np.uint8),cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL); lut=np.zeros(li.max()+1,np.uint8); lut[li[L3>0]]=L3[L3>0]; L3=np.where(u3,lut[li],0).astype(np.uint8)
for k in("wheelF","wheelR"):
    i=N.index(k)+1; c_,_=cv2.findContours((L3==i).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); m_=np.zeros_like(L3); cv2.fillPoly(m_,[cv2.convexHull(np.vstack(c_))],1); L3[(m_>0)&(L3==0)]=i
MAX=.52; TL=[]; ids=np.zeros((H*G,W*G),np.uint8); PN={}
for i,k in enumerate(N):
    ys,xs=np.where(L3==i+1); px=np.stack([(xs+.5)/G-.5,(ys+.5)/G-.5],1); s=px[::max(1,len(px)//4000)]; X=surf(k,s); c=X.mean(0)
    if k in("wheelF","wheelR"):
        w=PT["wF" if k=="wheelF" else "wR"]; X=surf(k,s); n=np.array([0,1.,0]); U=np.array([1.,0,0]); Vv=np.array([0,0,1.])
        XX=cam[1:4]+ray(px)*((w[1]-cam[2])/ray(px)[:,1])[:,None]; a=np.arctan2(XX[:,2]-w[2],XX[:,0]-w[0]); q=np.zeros(len(a),int)
        PN[k]=dict(c=w,n=n,U=U,V=Vv,wheel=True)
        for j in range(1):
            if (q==j).sum()<40: continue
            TL.append(dict(p=k,ang=(j+.5)/10*360-180,ord=j)); ids[ys[q==j],xs[q==j]]=len(TL)
        continue
    _,_,vt=np.linalg.svd(X-c,full_matrices=False); n=vt[2]; n=n if n@(cam[1:4]-c)>0 else -n
    # 판의 가로축을 차의 길이/폭 방향에 맞춘다
    ax=np.eye(3)[np.argmin(np.abs(n))]; U=ax-(ax@n)*n; U/=np.linalg.norm(U); Vv=np.cross(n,U); uv=np.stack([(X-c)@U,(X-c)@Vv],1); lo,hi=np.percentile(uv,.5,0),np.percentile(uv,99.5,0)
    nn=np.maximum(1,np.ceil((hi-lo)/MAX).astype(int))
    if k in("lampL","lampR","mirrorL","mirrorR","glass_"): nn=np.array([1,1])
    full=surf(k,px[::7]); g=np.stack([(full-c)@U,(full-c)@Vv],1)
    A=np.c_[px[::7]/100,np.ones(len(full)),(px[::7]/100)**2,px[::7,:1]*px[::7,1:]/1e4]; co,*_=np.linalg.lstsq(A,g,rcond=None); B=np.c_[px/100,np.ones(len(px)),(px/100)**2,px[:,:1]*px[:,1:]/1e4]; guv=B@co
    t=np.clip(((guv-lo)/(hi-lo)*nn).astype(int),0,nn-1); PN[k]=dict(c=c,n=n,U=U,V=Vv,nn=nn,cell=(hi-lo)/nn,ext=hi-lo,co=co,lo=lo,hi=hi)
    for iu in range(nn[0]):
        for iv in range(nn[1]):
            q=(t[:,0]==iu)&(t[:,1]==iv)
            if q.sum()<60:
                continue
            TL.append(dict(p=k,iu=iu,iv=iv)); ids[ys[q],xs[q]]=len(TL)
# 미러에 가려진 문과 창문 자리도 채워 둔다 (미러가 오기 전에 구멍이 보이지 않게)
idu=np.zeros((H*G,W*G),np.uint8); mk=cv2.dilate((L3==N.index("mirrorL")+1).astype(np.uint8),k5(13)); mk[(L3!=N.index("mirrorL")+1)&(L3!=N.index("door")+1)&(L3!=N.index("window")+1)]=0; ys,xs=np.where(mk>0); px=np.stack([(xs+.5)/G-.5,(ys+.5)/G-.5],1); side=(px[:,0]-703)*(773-836)-(px[:,1]-836)*(757-703)
for k,sel in (("door",side<0),("window",side>=0)):
    q_=px[sel]; P=PN[k]; B=np.c_[q_/100,np.ones(len(q_)),(q_/100)**2,q_[:,:1]*q_[:,1:]/1e4]; t=np.clip(((B@P["co"]-P["lo"])/(P["hi"]-P["lo"])*P["nn"]).astype(int),0,P["nn"]-1)
    for a_ in np.unique(t,axis=0):
        q=(t==a_).all(1)
        if q.sum()<60: continue
        TL.append(dict(p=k,iu=int(a_[0]),iv=int(a_[1]),under=1)); idu[ys[sel][q],xs[sel][q]]=len(TL)
print("판",len(TL)); cv2.imwrite("ids.png",ids); cv2.imwrite("idu.png",idu)
um=np.zeros((H,W),np.uint8); um[650:1000]=cv2.dilate((lab==N.index("mirrorL")+1).astype(np.uint8),k5(7))[650:1000]; cv2.imwrite("texu.png",cv2.inpaint(im,um,7,cv2.INPAINT_TELEA))
if __name__=="__main__":
    print({k:(v["nn"].tolist(),np.round(v["ext"],2).tolist()) for k,v in PN.items() if "nn" in v})
    # 가방 상자: 바닥 모서리 픽셀을 땅으로 내린다
    g=np.array([[401,992],[530,1030],[553,1019]],float); r=ray(g); P0=cam[1:4]+r*(-cam[3]/r[:,2])[:,None]; print(np.round(P0,3),np.linalg.norm(P0[1]-P0[0]),np.linalg.norm(P0[2]-P0[1]))
    t=ray(np.array([[530,901.]]))[0]; dxy=np.linalg.norm(P0[1][:2]-cam[1:3])/np.linalg.norm(t[:2]); print("높이",cam[3]+t[2]*dxy)

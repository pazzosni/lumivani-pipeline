# -*- coding: utf-8 -*-
"""후보를 앞_2(F.png)에 맞춰 옮긴다(차와 앞쪽 바닥 기준, 원근 변환). python align.py 후보/이름.png 결과.png"""
import cv2,sys,os,numpy as np
CAR=int(os.environ.get('CARONLY','1'))
# 손으로 찍은 같은 점: 번호판 네 귀, 앞날개 끝 둘, 전조등 끝, 왼 거울, 뒷바퀴 밑, 앞바퀴 밑
PF=[(158,999),(314,1007),(313,1044),(159,1034),(374,1099),(109,1077),(581,883),(203,779),(866,962),(660,1098)]
rd=lambda f:cv2.imdecode(np.fromfile(f,np.uint8),1); wr=lambda f,m:cv2.imencode(".png",m)[1].tofile(f)
def align(b,F,A,pts=None):
    H,W=F.shape[:2]; g=lambda m:cv2.cvtColor(m,6); f=g(F).astype(np.float32); hp=lambda a:a-cv2.GaussianBlur(a,(0,0),6); f0=hp(f); M=np.eye(3)
    sf=cv2.SIFT_create(6000,contrastThreshold=.01); k1,d1=sf.detectAndCompute(g(F),(A>200).astype(np.uint8)); k2,d2=sf.detectAndCompute(g(b),None); m=[u for u,v in cv2.BFMatcher().knnMatch(d1,d2,k=2) if u.distance<.75*v.distance]
    s0,ok0=cv2.estimateAffinePartial2D(np.float32([k1[u.queryIdx].pt for u in m]),np.float32([k2[u.trainIdx].pt for u in m]),method=cv2.RANSAC,ransacReprojThreshold=4)
    if pts is not None: s0,ok0=cv2.estimateAffine2D(np.float32(PF),np.float32(pts),method=cv2.LMEDS); ok0[:]=1; print("  손점 오차",np.round(np.linalg.norm(np.float32(PF)@s0[:,:2].T+s0[:,2]-pts,axis=1),1)); M=np.vstack([s0,[0,0,1]])
    elif ok0 is not None and ok0.sum()>=12: M=np.vstack([s0,[0,0,1]])
    print("  처음 맞춤 점",len(m),int(ok0.sum()),"배율",round(float(np.hypot(*s0[:2,0])),3))
    for it,(S,R) in enumerate([(96,40),(72,10),(72,5)]):
        c=hp(g(cv2.warpPerspective(b,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)).astype(np.float32)); p=[];q=[]
        for y in range(660,1560,24):
            for x in range(R,W-S-R,24):
                in_=A[y:y+S,x:x+S].mean()/255
                if in_<.9 and y<9999*CAR+1000*(1-CAR): continue     # 차 안쪽과 앞 바닥만 믿는다
                if y+S+R>H: continue
                t=f0[y:y+S,x:x+S]
                if t.std()<4: continue
                r=cv2.matchTemplate(c[y-R:y+S+R,x-R:x+S+R],t,cv2.TM_CCOEFF_NORMED); _,v,_,(k,i)=cv2.minMaxLoc(r)
                if v<.6 or k in(0,2*R) or i in(0,2*R): continue
                sx=.5*(r[i,k-1]-r[i,k+1])/(r[i,k-1]-2*r[i,k]+r[i,k+1]-1e-9); sy=.5*(r[i-1,k]-r[i+1,k])/(r[i-1,k]-2*r[i,k]+r[i+1,k]-1e-9)
                p.append((x+S/2,y+S/2)); q.append((x+S/2+k-R+sx,y+S/2+i-R+sy))
        p,q=np.float64(p),np.float64(q); d=np.linalg.norm(p-q,axis=1)
        q0=cv2.perspectiveTransform(q[None],M)[0]; M2,ok=cv2.findHomography(p,q0,cv2.RANSAC,1.0 if it else 2.0); print(f"  {it}: 칸 {len(p)} 쓴 칸 {int(ok.sum())} 어긋남 중앙 {np.median(d):.2f} 90% {np.percentile(d,90):.2f}"); M=M2
    return cv2.warpPerspective(b,M,(W,H),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE),M
if __name__=="__main__":
    F=rd("F.png"); A=cv2.imread("car_a.png",0)
    import json; PT=json.load(open('점.json',encoding='utf-8'))
    for f in sys.argv[1:]:
        print(f); o,M=align(rd(f),F,A,PT.get(os.path.basename(f))); wr(f.replace(".png","_맞춤.png"),o); print(np.round(M,4).tolist())

# -*- coding: utf-8 -*-
"""python 만들기.py 장소  : 설정_장소.json 으로 ..\\장소\\ 에 빈배경, 차_있음, 가방_닫힘을 만든다
설정: up=차를 지운 배경(차 밖은 후보 그대로), ground=앞_2 바닥을 쓸 다각형(없으면 up의 바닥을 쓰고 그림자만 곱한다), lev=섞는 단계, blur=[[x0,y0,x1,y1,세기]..] 글자 지우기"""
import cv2,sys,json,os,numpy as np
from align import rd,wr
H,W=1664,928
def pyr(a,b,m,n):
    """여러 단계로 이어 붙이기: 색은 넓게, 결은 좁게 섞는다"""
    a,b,m=[np.float32(cv2.copyMakeBorder(x,0,128,0,96,cv2.BORDER_REFLECT)) for x in (a,b,m)]; ga,gb,gm=[a],[b],[m]
    for _ in range(n): ga.append(cv2.pyrDown(ga[-1])); gb.append(cv2.pyrDown(gb[-1])); gm.append(cv2.pyrDown(gm[-1]))
    o=ga[n]*(1-gm[n][...,None])+gb[n]*gm[n][...,None]
    for i in range(n-1,-1,-1):
        s=ga[i].shape[1::-1]; la=ga[i]-cv2.pyrUp(ga[i+1],dstsize=s); lb=gb[i]-cv2.pyrUp(gb[i+1],dstsize=s); k=gm[i][...,None]; o=cv2.pyrUp(o,dstsize=s)+la*(1-k)+lb*k
    return o[:H,:W]
def poly(p,f=0):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(p,np.int32)],255); m=m.astype(np.float32)/255; return cv2.GaussianBlur(m,(0,0),f) if f else m
F,BG,BAG=[cv2.imread(x).astype(np.float32) for x in ("F.png","BG.png","BAG.png")]; A=cv2.imread("car_a.png",0).astype(np.float32)[...,None]/255
BG0=BG.copy()
def patch(im,z,keep):
    """다각형 z 안의 밝기 얼룩을 둘레 도로 색으로 고른다. keep(흰 선)은 계산에서 뺀다"""
    m=cv2.GaussianBlur(cv2.erode(poly(z),np.ones((3,3))),(0,0),3)[...,None]; ok=(1-np.maximum(cv2.dilate(poly(z),np.ones((9,9))),cv2.dilate(poly(keep),np.ones((7,7)))))[...,None]; b=lambda x,s:cv2.GaussianBlur(x,(0,0),s).reshape(H,W,-1)
    kp=(1-poly(keep))[...,None]; low=b(im*kp,5)/np.maximum(b(kp,5),1e-3); far=b(im*ok,18)/np.maximum(b(ok,18),1e-4); m=m*kp; return im+(far-low)*m
BG=patch(BG,[(540,1190),(590,1135),(690,1068),(752,1068),(757,1086),(718,1127),(658,1174),(640,1190)],[(915,925),(774,1062),(706,1124),(648,1168),(490,1322),(927,1664),(927,925)])
BG=patch(BG,[(886,965),(886,862),(927,862),(927,935),(900,952)],[(902,918),(927,918),(927,1000),(850,1000),(903,950),(924,930),(902,928)])
u8=lambda x:np.clip(np.round(x),0,255).astype(np.uint8)
def main(n):
    c=json.load(open(f"설정_{n}.json",encoding="utf-8")); D=f"../{n}"; os.makedirs(D,exist_ok=True); up=rd(c["up"]).astype(np.float32)
    for x0,y0,x1,y1,s in c.get("blur",[]):
        k=np.zeros((H,W),np.float32); k[y0:y1,x0:x1]=1; k=cv2.GaussianBlur(k,(0,0),2)[...,None]; up=up*(1-k)+cv2.GaussianBlur(up,(0,0),s)*k
    for z,dx,dy in c.get("clone",[]):     # 자국을 옆 바닥으로 덮는다
        k=poly(z,3)[...,None]; T=np.float32([[1,0,-dx],[0,1,-dy]]); sh=cv2.warpAffine(up,T,(W,H),borderMode=cv2.BORDER_REFLECT); lo=lambda x:cv2.GaussianBlur(x,(0,0),14); up=up*(1-k)+(sh-lo(sh)+lo(up))*k
    for z in c.get("patch",[]): up=patch(up,z,c.get("keep",[(0,0),(1,0),(1,1)]))
    if c.get("flat"):       # 지운 그림자의 옅은 테두리를 없앤다: 바닥의 큰 밝기 변화만 매끈한 3차 곡면으로 바꾼다
        z=cv2.erode(poly(c["flat"]),np.ones((7,7))); b=lambda x:cv2.GaussianBlur(x,(0,0),9).reshape(H,W,-1); low=b(up*z[...,None])/np.maximum(b(z),1e-3); yy,xx=np.where(z>0); f=lambda y,x:(lambda v,u:np.stack([v**i*u**j for i in range(4) for j in range(4-i)],-1))(y/800.-1.2,x/464.-1)
        co=np.linalg.lstsq(f(yy[::23],xx[::23]),low[yy[::23],xx[::23]],rcond=None)[0]; fit=np.zeros_like(up); fit[yy,xx]=f(yy,xx)@co; d=(fit-low)*(z>0)[...,None]; k=np.clip(cv2.distanceTransform((z>0).astype(np.uint8),cv2.DIST_L2,5)/40,0,1)[...,None]; up=up+d*k*.9
    if c.get("grain"):      # 뽑은 바닥이 매끈해서 원본 도로의 결을 옅게 얹는다
        k=poly(c["road"],3)[...,None]; up=up+(BG0-cv2.GaussianBlur(BG0,(0,0),4)).mean(2,keepdims=True).clip(-22,18)*k*c["grain"]*(1-cv2.dilate(((BG0.mean(2)>165)*1.).astype(np.float32),np.ones((9,9))))[...,None]
    if c.get("ground"):
        g=poly(c["ground"]); e=pyr(up,BG,g,c.get("lev",5)); e8=u8(e); w=cv2.GaussianBlur(cv2.erode(g,np.ones((5,5))),(0,0),2)[...,None]
        shad=e8+w*(F-BG)
        d=BAG-BG0; bag=e8+np.where(np.abs(d).max(2,keepdims=True)>0,1,0)*d*1.0
        hard=np.abs(d).max(2)>60; bag=np.where((cv2.dilate(hard.astype(np.uint8),np.ones((3,3)))>0)[...,None],BAG,bag)
    else:
        e8=u8(up); b=lambda x:cv2.GaussianBlur(x,(0,0),c.get("sg",5)); lum=lambda x:x.mean(2)
        ok=(1-A[...,0]); ok[cv2.dilate(A[...,0],np.ones((5,5)))>0]=0; r=b(lum(F)*ok)/np.maximum(b(lum(BG)*ok),1e-3)
        kk=b(ok); r=np.where(kk>.02,r,.12); r=np.clip(r,0,1); zone=poly(c["shadow"],6); r=1-(1-r)*zone; r=np.where(r>.985,1,r)[...,None]; shad=e8*r
        cv2.imwrite(f"그림자_{n}.png",u8(r*255))
        d=np.abs(BAG-BG0).max(2); body=np.zeros((H,W),np.uint8); 
        hd=cv2.imread("bag_a.png",0).astype(np.float32)[...,None]/255; rb=cv2.GaussianBlur(lum(BAG),(0,0),1.5)/np.maximum(cv2.GaussianBlur(lum(BG0),(0,0),1.5),1); rb=np.where(d>0,np.clip(rb,0,1),1)[...,None]
        bag=e8*rb*(1-hd)+BAG*hd
    car=u8(shad*(1-A)+F*A); inn=A[...,0]>=1; car[inn]=F.astype(np.uint8)[inn]
    wr(D+"/빈배경.png",e8); wr(D+"/차_있음.png",car); wr(D+"/가방_닫힘.png",u8(bag))
    df=np.abs(car.astype(int)-e8).max(2)>0; print(n,"차 안쪽 픽셀이 앞_2와 같음:",bool((car[inn]==F.astype(np.uint8)[inn]).all()),int(inn.sum()),"개 / 가장자리 섞은 픽셀",int(((A[...,0]>0)&~inn).sum()),"/ 차·그림자 밖 다른 픽셀 y범위",np.where(df.any(1))[0][[0,-1]])
if __name__=="__main__": main(sys.argv[1])

# 7번 끝 그림: 창밖을 막 떠오른 모습으로 바꾸고 주스 윗면을 기울인다
import cv2,numpy as np
rd=lambda f:cv2.imdecode(np.fromfile(f,np.uint8),1); wr=lambda f,i:cv2.imencode(".png",i)[1].tofile(f)
a=rd("그림/7_시작_01.png"); H,W=a.shape[:2]
g=cv2.cvtColor(a,6); dk=(g<70).astype(np.uint8); box=np.zeros((H,W),np.uint8); cv2.rectangle(box,(170,340),(790,920),1,-1)
fr=cv2.morphologyEx(dk*box,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); ff=(1-fr); ff[box==0]=0; m=np.zeros((H+2,W+2),np.uint8); im=(ff*255).copy(); cv2.floodFill(im,m,(650,560),128); win=(im==128).astype(np.uint8)
gc=np.full((H,W),cv2.GC_BGD,np.uint8); gc[win==1]=cv2.GC_PR_FGD
face=np.int32([(200,580),(290,575),(345,640),(365,740),(330,830),(300,920),(170,920)]); f=np.zeros((H,W),np.uint8); cv2.fillPoly(f,[face],1); gc[(f==1)]=cv2.GC_PR_BGD; gc[(win==1)&(f==0)]=cv2.GC_FGD
cv2.grabCut(a,gc,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); M=((gc==1)|(gc==3)).astype(np.uint8)
M=cv2.morphologyEx(M,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(15,15))); M[866:,700:]=0; cv2.fillPoly(M,[np.int32([(150,820),(255,828),(268,834),(298,849),(420,853),(420,940),(150,940)])],0); k=cv2.GaussianBlur(M.astype(np.float32),(0,0),1.1)[...,None]
w=rd("그림/7_창_03.png"); x0,y0,x1,y1=190,380,760,880; h2=int((x1-x0)*w.shape[0]/w.shape[1]); w=cv2.resize(w,(x1-x0,h2),interpolation=3)[:y1-y0]; w=np.pad(w,((0,max(0,y1-y0-len(w))),(0,0),(0,0)),mode="edge")
o=a.astype(np.float32); W2=o.copy(); W2[y0:y1,x0:x1]=(w.astype(np.float32)/255)**.82*255*1.03
o=o*(1-k)+W2.clip(0,255)*k
cx,yt,yb=605,936,1015; Y,X=np.mgrid[0:H,0:W].astype(np.float32); fy=np.interp(Y,[yt,952,966,yb],[0,1,1,0]); fx=np.clip((33-np.abs(X-cx))/2.5,0,1); dy=(X-cx)*.27*fy*fx
o=cv2.remap(o,X,(Y-dy).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
wr("그림/7_끝붙임.png",o.clip(0,255).astype(np.uint8)); wr("로그/m.png",M*255)
# 닫힌 문 그림: 새로 드러나는 오른쪽 벽의 밝기를 왼쪽 벽과 맞춘다
c=rd("그림/3_닫힘c_01.png").astype(np.float32); s=c.shape[1]/720; r=c[int(520*s):int(812*s),int(452*s):int(634*s)]; l=c[int(720*s):int(830*s),int(20*s):int(170*s)].reshape(-1,3); lu=r.mean(2); q=np.clip((lu-70)/20,0,1)[...,None]; t=r[lu>90].mean(0); print(l.mean(0),t); r[:]=r*(1-q)+(r*(l.mean(0)/t))*q; wr("그림/3_닫힘끝.png",c.clip(0,255).astype(np.uint8))
S=np.zeros((1100,1900,3),np.uint8); S[:1100,:619]=cv2.resize(o.clip(0,255).astype(np.uint8),(619,1100)); z=o[880:1060,520:700].clip(0,255).astype(np.uint8); S[:640,630:1270]=cv2.resize(z,(640,640)); S[:1100,1280:1899]=cv2.resize(c.clip(0,255).astype(np.uint8),(619,1100)); cv2.imencode(".jpg",S)[1].tofile("로그/t1.jpg")

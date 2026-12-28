# 가방만의 마스크 bag_a.png: 몸통 다각형 + (원본과 다른 픽셀로 찾은) 손잡이
import cv2,numpy as np
H,W=1664,928; S=8; q=lambda P:np.round((np.array(P,float)+.5)*S).astype(np.int32)
BG,B=cv2.imread("BG.png").astype(int),cv2.imread("BAG.png").astype(int); d=np.abs(B-BG).max(2)
b=[(310+x*.4-.5,760+y*.4-.5) for x,y in [(219,306),(226,296),(280,287),(345,293),(470,310),(598,329),(609,342),(608,645),(596,655),(560,672),(545,674),(530,671),(236,582),(228,570)]]
m=np.zeros((H*S//2,W*S),np.uint8); b2=np.array(b)-[0,500]; cv2.fillPoly(m,[q(b2)],255); a=np.zeros((H,W),np.float32); a[500:500+H//2]=cv2.resize(m,(W,H//2),interpolation=cv2.INTER_AREA)
z=np.zeros((H,W),np.uint8); z[848:886,436:512]=1; h=np.clip((d-10)/40.,0,1)*255*z; h=np.maximum(h,cv2.morphologyEx(h.astype(np.float32),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(5,5)))); a=np.maximum(a,h); cv2.imwrite("bag_a.png",a.astype(np.uint8))
k=a[...,None]/255; o=B*k+np.array((255,0,255))*(1-k); v=np.hstack([o[840:1050,380:640],B[840:1050,380:640]]); cv2.imwrite("x.png",cv2.resize(v.astype(np.uint8),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))

# -*- coding: utf-8 -*-
"""7번 중간 그림: 첫 그림(c7p_01)에 3번 첫 그림의 빈 홈을 정렬해 얹어 받침만 내려간 모습을 만든다."""
import cv2,numpy as np
R=lambda n:cv2.imdecode(np.fromfile("../그림/"+n,np.uint8),1)
T=R("c7p_01.png"); h,w=T.shape[:2]; gT=cv2.cvtColor(T,6)
S=np.float32([[.62,0,0],[0,.62,420]])
place=lambda n,M:cv2.warpAffine(R(n),M,(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
e=place("mEnd_04.png",S)
m=np.zeros((h,w),np.uint8); m[600:1100,20:500]=255      # 바퀴와 받침 둘레로 정렬
W=np.float32([[1,0,0],[0,1,0]])
g=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,6),(0,0),1.5)
cc,W=cv2.findTransformECC(g(T),g(e),W,cv2.MOTION_AFFINE,(3,200,1e-6),m,5); print("정렬",cc,W)
a=place("c3_a.png",S); a=cv2.warpAffine(a,W,(w,h),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
k=np.zeros((h,w),np.uint8)
P=[np.int32([[22,1012],[84,866],[165,872],[204,1000],[92,1050]]),np.int32([[262,1072],[326,1000],[330,930],[470,925],[498,1008],[405,1116]])]
for p in P: cv2.fillPoly(k,[p],255)
k=cv2.GaussianBlur(k,(0,0),4).astype(np.float32)[...,None]/255
# 둘레 띠의 평균 색을 맞춘다
ring=(cv2.dilate((k[...,0]>.5).astype(np.uint8),np.ones((25,25)))>0)&(k[...,0]<.05)
d=T[ring].mean(0)-a[ring].mean(0); print("색차",d)
o=np.clip(a+d,0,255)*k+T*(1-k)
cv2.imencode(".png",o.astype(np.uint8))[1].tofile("../그림/c7_mid.png")
c=lambda i:cv2.resize(i[560:1160,0:560],None,fx=1.7,fy=1.7)
cv2.imencode(".jpg",np.hstack([c(T),c(o.astype(np.uint8))]))[1].tofile("../로그/f7.jpg")

# -*- coding: utf-8 -*-
"""7번 배경 바꾸기: 차가 떠난 거리 그림(c7s_04, 2번과 같은 붉은 벽돌 상가)을 정렬해 첫 그림·중간 그림의 차 뒤 배경에만 넣는다. 끝 그림 c7_end2도 만든다."""
import cv2,numpy as np
R=lambda n:cv2.imdecode(np.fromfile("../그림/"+n,np.uint8),1); W=lambda n,i:cv2.imencode(".png",np.clip(i,0,255).astype(np.uint8))[1].tofile("../그림/"+n)
g=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,6),(0,0),1.5)
mid=R("c7_mid.png"); st=R("c7p_01.png"); e0=R("c7_끝원본.png"); s=R("c7s_04.png"); h,w=mid.shape[:2]
def al(T,I,y0,y1,x0=0,x1=864):
    m=np.zeros((h,w),np.uint8); m[y0:y1,x0:x1]=255; M=np.eye(2,3,dtype=np.float32); cc,M=cv2.findTransformECC(g(T),g(I),M,cv2.MOTION_AFFINE,(3,300,1e-7),m,5); print("정렬",round(cc,4),M.round(3).tolist())
    return cv2.warpAffine(I,M,(w,h),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
s=al(mid,s,950,1480)
# 끝 그림: 도로 앞쪽은 중간 그림 화소, 나머지는 s
k=np.zeros((h,w),np.float32); k[1130:]=1; k=cv2.GaussianBlur(k,(0,0),25)[...,None]
r=np.s_[1150:1500,30:400]; d=mid[r].mean((0,1))-s[r].mean((0,1)); print("색차",d); s=s+d
W("c7_end2.png",mid*k+s*(1-k))
# 차 윤곽(864x1536 좌표): 이 선 위쪽이 배경
P=np.float32([[0,103],[60,128],[200,180],[290,212],[340,245],[400,292],[480,350],[560,418],[610,460],[648,500],[680,498],[720,520],[756,552],[830,562],[920,575],[1060,597],[1200,635],[1340,680],[1440,715],[1500,742],[1530,752],[1547,768],[1548,785],[1562,792],[1570,850],[1572,905],[1566,958],[1600,968],[1628,985],[1630,1000],[1728,1000]])/2+[0,130]
m=np.zeros((h*4,w*4),np.uint8); cv2.fillPoly(m,[np.int32(np.vstack([P,[[864,0],[0,0]]])*4)],255)
m=cv2.GaussianBlur(cv2.resize(m,(w,h),interpolation=3),(0,0),.8).astype(np.float32)[...,None]/255
fade=np.clip((640-np.arange(h))/70.,0,1)[:,None,None]   # 오른쪽 도로는 부드럽게 원래 도로로
m=m*fade
for a,b in((st,"c7_start2.png"),(mid,"c7_mid2.png")): W(b,s*m+a*(1-m))

# -*- coding: utf-8 -*-
"""6번 첫 그림: 금속 테두리를 길 끝까지 잇고, 보도 이음 자국과 너무 새것 같은 노란 줄을 고친다."""
import cv2,numpy as np
R=lambda n:cv2.imdecode(np.fromfile("../그림/"+n,np.uint8),1).astype(np.float32)
o=R("c6C_02.png"); h,w=o.shape[:2]; a=o.copy()
# 테두리: 원근으로 줄여 y 520~752 구간에 다시 그린다. 원본 y 752~1000 구간의 무늬를 쓴다
Y=np.array([520,580,640,700,752.]); L=np.array([99,113,132,152,169.]); X=np.array([104,127,154,176,196.])
sy=np.array([752,1000.]); sL=np.array([169,215.]); sR=np.array([196,254.])
y,x=np.mgrid[0:h,0:w].astype(np.float32); l=np.interp(y,Y,L); r=np.interp(y,Y,X); wd=r-l; u=(x-l)/wd
v=((1/np.interp(y,Y,X-L)-1/27.)*27*6)%1; v=1-np.abs(2*v-1); my=752+v*248
mx=np.interp(my,sy,sL)+u*(np.interp(my,sy,sR)-np.interp(my,sy,sL))
s=cv2.remap(o,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_AREA)
m=((y>=520)&(y<=754)&(u>=0)&(u<=1)).astype(np.float32); g=((y>=520)&(y<=754)&(u<0)&(u>-.22)).astype(np.float32)
m=cv2.GaussianBlur(m,(0,0),.7)[...,None]; g=cv2.GaussianBlur(g,(0,0),.7)[...,None]
a=a*(1-g)+np.float32([18,20,22])*g; a=a*(1-m)+s*m
# 노란 줄: 채도·밝기를 낮추고 검은 줄은 녹 색으로
H=cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),40).astype(np.float32)
z=np.zeros((h,w),np.float32); 
for x0,y0,x1,y1 in((295,715,350,775),(408,835,500,930),(545,1040,725,1215)): z[y0:y1,x0:x1]=1
yel=((H[...,0]>18)&(H[...,0]<36)).astype(np.float32)*np.clip((H[...,1]-110)/60,0,1)*z
blk=np.clip((62-a.max(2))/20,0,1)*cv2.dilate((yel>.5).astype(np.uint8),np.ones((9,9)))*z
yel=cv2.GaussianBlur(yel,(0,0),.8)[...,None]; blk=cv2.GaussianBlur(blk.astype(np.float32),(0,0),.8)[...,None]
rng=np.random.default_rng(1); n=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),3); n=(n/n.std())[...,None]
gy=a.mean(2,keepdims=True); a=a*(1-yel)+((gy+(a-gy)*.72)*(.82+.06*n))*yel; a=a*(1-blk)+(a*.6+np.float32([30,42,66])*.8+4*n)*blk
# 보도의 밝기 이음(y 약 905)을 아래쪽 색으로 완만히
c=a[960:1040,20:120].mean((0,1))-a[820:890,20:120].mean((0,1)); print("보도 색차",c)
k=np.zeros((h,w),np.uint8); cv2.fillPoly(k,[np.int32([[0,560],[96,560],[126,640],[146,700],[164,752],[200,908],[0,908]])],255)
k=cv2.GaussianBlur(k,(0,0),1).astype(np.float32)/255*np.clip((y-560)/250,0,1); a+=k[...,None]*c
cv2.imencode(".png",np.clip(a,0,255).astype(np.uint8))[1].tofile("../그림/c6_합.png")

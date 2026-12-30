"""521~537: 앞 범퍼 흡입구 틈으로 뒤쪽 노을이 새어 보이는 작은 점을 둘레 색으로 메운다 (원본 hd12_4차)"""
import cv2,numpy as np
for f in range(521,538):
    p=f'hd12/{f:04d}.png'; a=cv2.imdecode(np.fromfile(f'hd12_4차/{f:04d}.png','u1'),1); y0,y1,x1=1130,1270,640; s=a[y0:y1,:x1].astype(int); m=((s[...,2]-s[...,0]>12)&(s[...,2]>45)).astype('u1')
    M=np.zeros(a.shape[:2],'u1'); M[y0:y1,:x1]=cv2.dilate(m,np.ones((9,9))); print(f,int(m.sum()),end=' | '); cv2.imencode('.png',cv2.inpaint(a,M,5,cv2.INPAINT_TELEA))[1].tofile(p)

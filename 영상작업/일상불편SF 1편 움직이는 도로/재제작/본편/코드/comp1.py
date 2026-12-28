# -*- coding: utf-8 -*-
"""1번 첫 그림: c1f_08의 앞유리 밖(앞차 번호판·글자, 간판)과 핸들 가운데만 편집본으로 바꾼다."""
import sys,cv2,numpy as np
rd=lambda f:cv2.imdecode(np.fromfile(f,np.uint8),1)
o=rd("../그림/c1f_08.png"); e=rd("../그림/c1g_01.png"); h,w=o.shape[:2]
g=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(0,0),1.5)
m=np.zeros((h,w),np.uint8); m[330:1450,20:-20]=255
_,W=cv2.findTransformECC(g(o),g(e),np.eye(2,3,dtype=np.float32),cv2.MOTION_AFFINE,(3,300,1e-7),m,5)
a=cv2.warpAffine(e,W,(w,h),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
cv2.imencode(".png",a)[1].tofile("../그림/c1g_01_맞춤.png"); print(W.round(3).tolist())
v=np.hstack([o[250:1150],a[250:1150]]); cv2.imencode(".jpg",v)[1].tofile("../로그/c1cmp.jpg")
def mask(p,s):
    m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32([[x,y+250] for x,y in p])],255); return cv2.GaussianBlur(m,(0,0),s)[...,None]/255.
r=o.astype(float)
for p,s in (([(652,332),(870,328),(870,462),(716,462),(700,446),(664,424),(652,410)],3),([(588,413),(655,413),(655,424),(600,424)],2),([(384,143),(472,143),(472,196),(384,196)],3),([(-5,60),(100,82),(60,112),(28,112),(10,150),(-5,150)],3),([(532,645),(622,645),(622,712),(532,712)],5)):
    k=mask(p,s); s0=k[...,0]; ring=(cv2.GaussianBlur(s0,(0,0),8)>.05)&(s0<.05)
    src=a.astype(float); d=np.clip(np.median(o[ring].astype(float)-src[ring],0),-18,18); r=r*(1-k)+(src+d)*k
r=np.clip(r,0,255).astype(np.uint8); q=np.zeros((h,w),np.uint8); q[250+450:250+472,410:445]=255; r=cv2.inpaint(r,q,4,cv2.INPAINT_TELEA)
b=mask([(750,343),(788,343),(788,370),(750,370)],4); r=(r*(1-b)+cv2.GaussianBlur(r,(0,0),12)*b+.5).astype(np.uint8)
cv2.imencode(".png",r)[1].tofile("../그림/c1_a.png"); cv2.imencode(".jpg",r[250:1150])[1].tofile("../로그/c1_a.jpg")

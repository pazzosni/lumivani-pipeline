# -*- coding: utf-8 -*-
"""4번 첫·끝 그림. 롤러 위치는 그대로, 판이 왼쪽으로 D화소 가면 롤러는 D/반지름만큼 반시계로 돈다(미끄러짐 없는 구름)."""
import cv2,numpy as np
o=cv2.imdecode(np.fromfile("../그림/c4d_07.png",np.uint8),1); h,w=o.shape[:2]; D=230; Rr=122
q=np.zeros((h,w),np.uint8)
cv2.ellipse(q,(138,990),(34,24),0,0,360,255,-1); q[1000:]=np.where(np.arange(1000,h)[:,None]>0,q[1000:],0); q[999:1030,100:180]=0
cv2.ellipse(q,(254,1100),(14,26),0,0,360,255,-1); q[1060:1140,:243]=0
o=cv2.inpaint(o,q,5,cv2.INPAINT_TELEA)
yy,xx=np.mgrid[0:h,0:w].astype(np.float32); sl=17/864
edge=286+xx*sl; bot=436+xx*sl                     # 판 윗모서리, 아랫모서리
d=np.where(yy>=edge,D,D*(.45+.55*np.clip(yy/edge,0,1)))
xs=xx+d; xs=np.where(xs>w-1,2*(w-1)-xs,xs); mvd=cv2.remap(o,xs.astype(np.float32),(yy+(xs-xx)*sl).astype(np.float32),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
m=(yy<bot-1).astype(np.float32); m=cv2.GaussianBlur(m,(0,0),.8)[...,None]
e=o*(1-m)+mvd*m
for cx,cy in ((308,597),(645,607)):
    M=cv2.getRotationMatrix2D((cx,cy),np.degrees(D/Rr),1); r=cv2.warpAffine(o,M,(w,h),flags=cv2.INTER_LANCZOS4)
    k=np.zeros((h,w),np.uint8); cv2.circle(k,(cx,cy),108,255,-1); k=cv2.GaussianBlur(k,(0,0),3)[...,None]/255.; e=e*(1-k)+r*k
e=np.clip(e+.5,0,255).astype(np.uint8)
for n,i in (("c4_a",o),("c4_b",e)): cv2.imencode(".png",i)[1].tofile("../그림/%s.png"%n)
cv2.imencode(".jpg",np.hstack([o,e])[:1340])[1].tofile("../로그/c4ab.jpg")
# 체인 고리와 톱니바퀴에 정비용 노란 칠: 체인은 위쪽이 왼쪽으로, 아래쪽이 오른쪽으로 5칸, 톱니바퀴는 반시계로 같은 만큼
def paint(i,cx,cy,rx,ry,ang,seed):
    k=np.zeros((h,w),np.float32); cv2.ellipse(k,(int(cx),int(cy)),(rx,ry),ang,0,360,1,-1)
    n=np.random.default_rng(seed).normal(0,1,(h//5+1,w//5+1)).astype(np.float32); n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)
    k=cv2.GaussianBlur(k*(n>-.85),(0,0),1.1)[...,None]*.92; L=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(float)[...,None]
    y=np.clip(L*np.array([.2,1.25,1.42])+np.array([8,34,40]),0,235)
    return np.clip(i*(1-k)+y*k+.5,0,255).astype(np.uint8)
S=[(785,967,24,17,8),(563,937,24,17,8),(384,1250,24,16,-4),(300,1168,20,13,-60)]
T=[(563,937,24,17,8),(341,902,24,17,10),(598,1238,24,16,-4),(302,1030,20,13,65)]
a,b=o,e
for n,(s,t) in enumerate(zip(S,T)): a=paint(a,*s,n); b=paint(b,*t,n)
for n,i in (("c4_c",a),("c4_d",b)): cv2.imencode(".png",i)[1].tofile("../그림/%s.png"%n)
cv2.imencode(".jpg",np.hstack([a,b])[440:1340])[1].tofile("../로그/c4cd.jpg")

"""8번 첫 그림: 해변 사진 + 같은 객실 렌더 + 여행자"""
import cv2,numpy as np
R=lambda p:cv2.imdecode(np.fromfile(p,np.uint8),1).astype(np.float32)/255
P=R("_작업_v2/8/000.png"); x=R("그림_v2/key8_01.png"); g=x[...,1]-np.maximum(x[...,0],x[...,2]); a=1-np.clip((g-.08)/.22,0,1); a=cv2.erode(a,np.ones((3,3))); a[:20]=a[-20:]=0; a[:,:20]=a[:,-20:]=0
c,l,s,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8)); a=a*cv2.dilate((l==1+np.argmax(s[1:,4])).astype(np.uint8),np.ones((5,5))); x[...,1]=np.minimum(x[...,1],np.maximum(x[...,0],x[...,2])*1.02)
ys,xs=np.where(a>.5); q=(822-646)/(ys.max()-ys.min()); M=np.float32([[q,0,424-q*xs.mean()],[0,q,646-q*ys.min()]]); W=cv2.warpAffine(cv2.GaussianBlur(x*a[...,None],(0,0),.5/q),M,(720,1280),flags=1); A=cv2.warpAffine(cv2.GaussianBlur(a,(0,0),.5/q),M,(720,1280),flags=1)[...,None]
sh=np.zeros((1280,720),np.float32)
for cx,cy,rx,ry,d in ((418,820,16,3,.45),(424,819,34,7,.30)): t=np.zeros_like(sh); cv2.ellipse(t,(cx,cy),(rx,ry),0,0,360,1.,-1); sh=1-(1-sh)*(1-d*cv2.GaussianBlur(t,(0,0),ry*.7))
o=P*(1-sh[...,None])*(1-A)+W; cv2.imencode(".png",(o.clip(0,1)*255).astype(np.uint8))[1].tofile("그림_v2/8_첫.png")

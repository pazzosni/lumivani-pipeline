# -*- coding: utf-8 -*-
"""하이파이브 컷(yG_03) 바니 털색 보정: 베이지 → 다른 컷의 크림색. 움직임은 그대로. → 후보영상_v2\yG_03c.mp4"""
import cv2,numpy as np,subprocess
raw=subprocess.run(["ffmpeg","-loglevel","error","-i","후보영상_v2/yG_03.mp4","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,1280,720,3)
def fix(f):
    l=cv2.cvtColor(f.astype(np.float32)/255,cv2.COLOR_BGR2LAB); L,a,b=cv2.split(l); C=np.hypot(a,b); h=np.degrees(np.arctan2(b,a))
    s=lambda x,p,q: np.clip((x-p)/(q-p),0,1)
    m=s(L,45,62)*s(C,5,9)*(1-s(C,34,44))*s(h,28,42)*(1-s(h,95,105))      # 살구~베이지, 진한 노랑 목도리·분홍은 제외
    x=np.linspace(0,1,720)[None]; m=m*np.where(x>.42,1,0); y=np.linspace(0,1,1280)[:,None]
    m=m.astype(np.float32); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9))); m=cv2.GaussianBlur(m,(0,0),4)
    # 가장 큰 덩어리(바니)만
    n,lab,st,_=cv2.connectedComponentsWithStats((m>.35).astype(np.uint8)); keep=np.isin(lab,[i for i in range(1,n) if st[i,4]>15000]).astype(np.float32); m*=cv2.GaussianBlur(cv2.dilate(keep,np.ones((15,15))),(0,0),4)
    L2=100-(100-L)*.62; a2=a*.35; b2=b*.62; o=cv2.merge([L+(L2-L)*m,a+(a2-a)*m,b+(b2-b)*m]); return np.clip(cv2.cvtColor(o,cv2.COLOR_LAB2BGR)*255,0,255).astype(np.uint8),m
R=[fix(f) for f in F]
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","16","-i","-","-c:v","libx264","-crf","12","-pix_fmt","yuv420p","후보영상_v2/yG_03c.mp4"],stdin=subprocess.PIPE)
for o,_ in R: p.stdin.write(o.tobytes())
p.stdin.close();p.wait()
k5=cv2.imdecode(np.fromfile("v_k5.png",np.uint8),1); T=[]
for i in (2,9,11,18): T+=[F[i],R[i][0]]
g=np.hstack([cv2.resize(t,(230,409)) for t in T]+[cv2.resize(cv2.cvtColor((R[18][1]*255).astype(np.uint8),cv2.COLOR_GRAY2BGR),(230,409)),cv2.resize(k5,(230,409))]); cv2.imencode(".jpg",g)[1].tofile("preview/fixG.jpg")

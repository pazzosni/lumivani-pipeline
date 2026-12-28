# -*- coding: utf-8 -*-
"""6번(602): 흰 차 그릴에 57~71장째 생기는 엠블럼을 옆 그릴 무늬로 덮는다. python 엠블럼지움.py 입력 출력|-(보기만)"""
import sys,subprocess,cv2,numpy as np
i,o=sys.argv[1:3]; w,h=720,1280
F=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",i,"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(-1,h,w,3).copy()
V=[]
for n in range(54,74):
    cx,cy=np.interp(n,[60,64,68],[642,678,713]),np.interp(n,[60,64,68],[643,658,676])
    if n<60: cx-=8.9*(60-n); cy-=3.9*(60-n)
    if n>68: cx+=9.2*(n-68); cy+=4.3*(n-68)
    f=F[n]; b=f.copy(); s=np.zeros((h,w),np.float32)
    if o!="-" and 56<=n<=71:
        X,Y=np.meshgrid(np.arange(w),np.arange(h)); e=((X-cx)/19)**2+((Y-cy)/14)**2
        s=np.clip((1.25-e)/.35,0,1).astype(np.float32)
        # 앞의 회색 차(밝고 넓은 면)는 건드리지 않는다
        g=cv2.cvtColor(f,6); big=cv2.morphologyEx((g>105).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(25,25)))
        s=s*(1-big); s=cv2.GaussianBlur(s,(0,0),.8)[...,None]
        M=np.float32([[1,0,42],[0,1,-1.5]]); src=cv2.warpAffine(f,M,(w,h),flags=cv2.INTER_CUBIC)
        F[n]=np.clip(src*s+f*(1-s),0,255)
    x0=int(np.clip(cx-70,0,w-140)); y0=int(cy-50); V.append(cv2.resize(np.vstack([b[y0:y0+100,x0:x0+140],F[n][y0:y0+100,x0:x0+140]]),None,fx=1.4,fy=1.4))
cv2.imencode(".jpg",np.vstack([np.hstack(V[:10]),np.hstack(V[10:])]))[1].tofile("../로그/emb.jpg")
if o!="-":
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","slow","-pix_fmt","yuv420p",o],stdin=subprocess.PIPE); p.stdin.write(F.tobytes()); p.stdin.close(); p.wait()

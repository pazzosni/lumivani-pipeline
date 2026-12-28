# -*- coding: utf-8 -*-
"""2번 컷: 회색 차 뒤 글자 무늬를 프레임마다 지우고, 오른쪽 끝(번호판 모서리)을 잘라 720x1280으로. python c2손질.py 입력 출력"""
import sys,subprocess,cv2,numpy as np
w,h=720,1280
F=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(-1,h,w,3)
K=[14,20,26,32,38,44,50,56,62,68,74,80]; X=[272,262,248,231,215,203,197,190,187,183,180,175]; Y=[81,79,75,71,69,65.5,66,62.5,61,60.5,59.5,57]
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","12","-preset","slow","-pix_fmt","yuv420p",sys.argv[2]],stdin=subprocess.PIPE)
rng=np.random.default_rng(1); cw=698; ch=int(round(cw*16/9)); y0=(h-ch)//2
for n,f in enumerate(F):
    f=f.copy()
    if n>=14:
        x=460+np.interp(n,K,X); y=600+np.interp(n,K,Y); m=np.zeros((h,w),np.uint8)
        cv2.fillPoly(m,[np.int32([(x-19,y-5),(x+25,y-7),(x+25,y+3),(x-17,y+5)])],255); g=f.astype(float); s=cv2.GaussianBlur(f,(0,0),5,sigmaY=1.5).astype(float)
        for c in range(int(x-24),min(w,int(x+31))):
            t=int(round(y-9-(c-x)*.05)); g[t:t+20,c]=s[t,c]+(s[t,c]-s[t-6,c])/6*np.arange(20)[:,None]*.5
        nz=rng.normal(0,1.2,(h,w,1)); a=cv2.GaussianBlur(m,(0,0),1)[...,None]/255.
        f=np.clip(f*(1-a)+(g+nz)*a,0,255).astype(np.uint8)
    p.stdin.write(cv2.resize(f[y0:y0+ch,:cw],(w,h),interpolation=cv2.INTER_LANCZOS4).tobytes())
p.stdin.close(); p.wait()

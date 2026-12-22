# -*- coding: utf-8 -*-
r"""속도 재기: python spd.py v3_01 x0 y0 x1 y1 [열수] → preview\spd_*.jpg (원본 16fps 모든 프레임, 구역 확대) + 프레임별 움직임 막대
구역은 0~1 비율. 움직임 = 구역 안 광학흐름 상위 10% 평균(720폭 기준 px/프레임)"""
import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); n=sys.argv[1]; b=list(map(float,sys.argv[2:6])) if len(sys.argv)>5 else [0,.1,1,.6]; C=int(sys.argv[6]) if len(sys.argv)>6 else 9
p=n if os.path.exists(n) else os.path.join(H,"후보영상",n+".mp4"); n=os.path.splitext(os.path.basename(n))[0]
raw=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-vf","scale=720:1280","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
fps=eval(subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=r_frame_rate","-of","csv=p=0",p],capture_output=True,text=True).stdout.strip().strip(","))
F=np.frombuffer(raw,np.uint8).reshape(-1,1280,720,3); x0,x1=int(b[0]*720),int(b[2]*720); y0,y1=int(b[1]*1280),int(b[3]*1280)
R=[f[y0:y1,x0:x1] for f in F]; M=[0.]
try:
    import cv2
    g=[cv2.resize(cv2.cvtColor(r,cv2.COLOR_RGB2GRAY),None,fx=.5,fy=.5) for r in R]
    for a,c in zip(g,g[1:]):
        m=np.linalg.norm(cv2.calcOpticalFlowFarneback(a,c,None,.5,4,21,3,5,1.1,0),axis=2)*2; M.append(float(np.sort(m.ravel())[-m.size//10:].mean()))
except ImportError:
    for a,c in zip(R,R[1:]): M.append(float(np.abs(a.astype(int)-c).mean()))
w=1700//C; h=int((y1-y0)*w/(x1-x0)); T=[]
for i,r in enumerate(R):
    t=Image.fromarray(r).resize((w,h)); d=ImageDraw.Draw(t); d.text((3,1),f"{i} {i/fps:.2f}",fill="red",font_size=18,stroke_width=2,stroke_fill="white"); d.rectangle((0,h-6,min(w,int(M[i]*w/20)),h),fill="lime"); T.append(t)
G=Image.new("RGB",(w*C,h*((len(T)+C-1)//C)))
for i,t in enumerate(T): G.paste(t,(i%C*w,i//C*h))
G.save(os.path.join(H,"preview",f"spd_{n}.jpg"),quality=85)
print(n,f"{fps:g}fps {len(F)}장"," ".join(f"{i}:{m:.1f}" for i,m in enumerate(M)))

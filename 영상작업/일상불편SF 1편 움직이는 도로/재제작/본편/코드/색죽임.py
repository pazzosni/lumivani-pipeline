# -*- coding: utf-8 -*-
"""4번: 튀는 노랑·주황을 때 탄 낡은 페인트 색으로 낮춘다(모양·움직임은 그대로). python 색죽임.py 입력 출력"""
import sys,subprocess,cv2,numpy as np
i,o=sys.argv[1:3]; w,h=720,1280
F=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",i,"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(-1,h,w,3)
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","%dx%d"%(w,h),"-r","30","-i","-","-c:v","libx264","-crf","12","-preset","slow","-pix_fmt","yuv420p",o],stdin=subprocess.PIPE)
for f in F:
    H=cv2.cvtColor(f,cv2.COLOR_BGR2HSV).astype(np.float32); hh,s,v=H[...,0],H[...,1],H[...,2]
    y=((hh>19)&(hh<38)).astype(np.float32)*np.clip((s-95)/70,0,1)*np.clip((v-60)/50,0,1)
    r=((hh>4)&(hh<=19)).astype(np.float32)*np.clip((s-150)/50,0,1)*np.clip((v-120)/50,0,1)
    y=cv2.GaussianBlur(cv2.dilate(y,np.ones((3,3))),(0,0),1.2)[...,None]; r=cv2.GaussianBlur(r,(0,0),1.2)[...,None]
    f=f.astype(np.float32); g=f.mean(2,keepdims=True)
    a=(g+(f-g)*.33)*np.array([.80,.76,.86],np.float32); b=(g+(f-g)*.55)*.85
    f=f*(1-y)+a*y; f=f*(1-r)+b*r
    p.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()

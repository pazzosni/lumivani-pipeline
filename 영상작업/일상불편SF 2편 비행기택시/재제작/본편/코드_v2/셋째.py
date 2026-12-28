# 셋째.py : 3번 앞(0~80)과 뒤(56~136)를 겹치는 60~76에서 부드럽게 이어 137장으로
import cv2,subprocess,numpy as np
def V(f):
    c=cv2.VideoCapture(f); o=[]
    while 1:
        k,x=c.read()
        if not k: return o
        o.append(x)
a,b=V("_작업_v2/폄/c3f_j.mp4"),V("_작업_v2/폄/c3b_j.mp4"); assert len(a)==81 and len(b)==81
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","fast","-pix_fmt","yuv420p","_작업_v2/폄/c3_j.mp4"],stdin=-1)
for n in range(137):
    t=min(max((n-59)/17,0),1); x=a[n] if t==0 else b[n-56] if t==1 else cv2.addWeighted(a[n],1-t,b[n-56],t,0); p.stdin.write(x.tobytes())
p.stdin.close(); p.wait()

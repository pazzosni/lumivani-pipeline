# 옷색.py : 3번 여행자의 옷(올리브)·가방(자줏빛)·의자 색을 1·5·7번과 같은 진하기로. c3_j -> c3_j2
import cv2,subprocess,numpy as np
v=cv2.VideoCapture("_작업_v2/폄/c3_j.mp4"); p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","fast","-pix_fmt","yuv420p","_작업_v2/폄/c3_j2.mp4"],stdin=-1)
box=np.zeros((1280,720),np.float32); box[575:1110,215:455]=1; box=cv2.GaussianBlur(box,(0,0),5); st=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
while 1:
    k,f=v.read()
    if not k: break
    x=f.astype(np.float32)/255; h=cv2.cvtColor(x,cv2.COLOR_BGR2HSV); H,s,V=h[...,0],h[...,1],h[...,2]
    g=st(H,48,60)*(1-st(H,105,120))*st(s,.2,.3)*box; r=np.maximum(st(H,318,328)*(1-st(H,352,358)),0)*st(s,.4,.55)*box; t=st(H,125,135)*(1-st(H,170,180))*st(s,.3,.45)*box; g,r,t=[cv2.GaussianBlur(m,(0,0),1.2) for m in (g,r,t)]
    h[...,1]=s*(1-.22*g-.10*r-.35*t); h[...,2]=V*(1-.20*g-.22*r); p.stdin.write((cv2.cvtColor(h,cv2.COLOR_HSV2BGR)*255).round().clip(0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()

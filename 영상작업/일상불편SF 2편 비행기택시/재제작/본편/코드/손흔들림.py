# -*- coding: utf-8 -*-
"""멈춘 카메라 컷에 손에 든 듯한 약한 흔들림을 화면 전체에 준다(프레임 수·속도 그대로). python 손흔들림.py 입력 출력 [부딪히는 프레임]"""
import sys,subprocess,cv2,numpy as np
i,o=sys.argv[1:3]; hit=int(sys.argv[3]) if len(sys.argv)>3 else None; w,h=720,1280
F=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",i,"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(-1,h,w,3)
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","%dx%d"%(w,h),"-r","30","-i","-","-c:v","libx264","-crf","12","-preset","slow","-pix_fmt","yuv420p",o],stdin=subprocess.PIPE)
S=lambda t,f,a:np.sin(2*np.pi*f*t+a)
for n,f in enumerate(F):
    t=n/30; x=5*S(t,.31,.4)+2.2*S(t,.83,1.9)+.7*S(t,1.9,.2); y=4*S(t,.27,2.1)+2*S(t,.71,.3)+.7*S(t,2.2,1.1); r=.10*S(t,.37,.8)
    if hit is not None and n>=hit: u=(n-hit)/30; y+=3.2*np.exp(-u*7)*np.sin(2*np.pi*4*u)
    M=cv2.getRotationMatrix2D((w/2,h/2),r,1.03); M[:,2]+=(x,y); p.stdin.write(cv2.warpAffine(f,M,(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT).tobytes())
p.stdin.close(); p.wait()

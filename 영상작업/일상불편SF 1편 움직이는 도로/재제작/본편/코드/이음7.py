# -*- coding: utf-8 -*-
"""7번: 받침 내려감(A 41장) + 차가 빠져나감(B, 첫 장은 겹치므로 뺌). B의 색을 A 끝에 맞춰 이음매 밝기 튐을 없앤다. python 이음7.py A B 결과"""
import sys,subprocess,cv2,numpy as np
def L(n): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",n,"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(-1,1280,720,3)
A,B=L(sys.argv[1]),L(sys.argv[2]); D=A[-1].astype(np.float32)-B[0].astype(np.float32); print("첫 장 색차",D.mean((0,1)))
low=cv2.GaussianBlur(D,(0,0),45); G=D.mean((0,1))
out=list(A)+[np.clip(b.astype(np.float32)+low*max(0,1-i/40)+G*min(1,i/40),0,255).astype(np.uint8) for i,b in enumerate(B) if i]
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","slow","-pix_fmt","yuv420p",sys.argv[3]],stdin=subprocess.PIPE)
for f in out: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); o=np.array(out,np.float32); print("밝기",np.round(o[36:47].mean((1,2,3)),1),"차",np.round(np.abs(np.diff(o[36:47],axis=0)).mean((1,2,3)),2))

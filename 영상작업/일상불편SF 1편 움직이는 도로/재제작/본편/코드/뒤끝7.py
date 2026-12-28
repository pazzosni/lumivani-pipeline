# -*- coding: utf-8 -*-
"""7번(744): 차가 화면을 나가는 마지막 3장(77~79)의 뭉개진 뒤끝을 76번 장의 차 뒷부분으로 바꾼다. 배경은 차가 떠난 80번 장. python 뒤끝7.py 입력 출력"""
import sys,subprocess,cv2,numpy as np
i,o=sys.argv[1:3]; w,h=720,1280
F=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",i,"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(-1,h,w,3).copy().astype(np.float32)
B=F[80]; S=F[76]
P=np.int32([[732,148],[742,134],[762,124],[800,113],[845,101],[845,476],[775,474],[757,460],[738,465],[690,467],[685,447],[722,436],[692,414],[668,400],[661,350],[667,334],[708,322],[704,285],[701,200],[712,165]])-[120,-200]
m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[P],1); a=cv2.GaussianBlur(m.astype(np.float32),(3,3),1.2)
r=np.clip(cv2.GaussianBlur(S.mean(2),(0,0),9)/cv2.GaussianBlur(B.mean(2),(0,0),9),.2,1.05); g=np.clip((np.arange(h)-600)/40.,0,1)[:,None]; r=1+(r-1)*g   # 바닥 그림자
def step(p,q):  # 75->76 이동량을 재 본다
    A=cv2.cvtColor(F[p][400:600,520:].astype(np.uint8),6).astype(np.float32); C=cv2.cvtColor(F[q][400:600,520:].astype(np.uint8),6).astype(np.float32); return cv2.phaseCorrelate(A,C,cv2.createHanningWindow(A.shape[::-1],5))
print("이동량",step(74,75),step(75,76),step(76,77)); V=float(sys.argv[3]) if len(sys.argv)>3 else 45
for n in (77,78,79):
    M=np.float32([[1,0,V*(n-76)],[0,1,-1.0*(n-76)]]); W=lambda x,b,f=cv2.INTER_LINEAR:cv2.warpAffine(x,M,(w,h),flags=f,borderMode=cv2.BORDER_CONSTANT,borderValue=b)
    A=W(a,0)[...,None]; F[n]=W(S,0)*A+B*W(r.astype(np.float32),1)[...,None]*(1-A)
F=np.clip(F,0,255).astype(np.uint8)
cv2.imencode(".jpg",np.hstack([F[n][200:760,440:] for n in range(74,81)]))[1].tofile("../로그/tail.jpg")
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","slow","-pix_fmt","yuv420p",o],stdin=subprocess.PIPE); p.stdin.write(F.tobytes()); p.stdin.close(); p.wait()

"""6번 뒷부분: 갈고리가 비켜난 자리의 검은 얼룩을 고리와 같은 쇠 색으로 메운다. python 얼룩메움.py 입력 출력"""
import sys,cv2,numpy as np,subprocess
c=cv2.VideoCapture(sys.argv[1]); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
H,W=F[0].shape[:2]; X0,X1,Y0,Y1=252,292,590,630; yy,xx=np.mgrid[Y0:Y1,X0:X1]; R=np.random.default_rng(3); no=cv2.GaussianBlur(R.normal(0,1,(Y1-Y0,X1-X0)).astype(np.float32),(0,0),2.2)*12
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","%dx%d"%(W,H),"-r","30","-i","-","-c:v","libx264","-crf","10","-pix_fmt","yuv420p",sys.argv[2]],stdin=subprocess.PIPE)
for n,f in enumerate(F):
    if n>=37:
        r=f[Y0:Y1,X0:X1].astype(np.float32); m=(r.mean(2)<20).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),1.0)[...,None]
        s=58+(yy-608)*.75-abs(xx-268)*.55+no; col=np.stack([s*1.0,s*1.0,s*.98],-1).clip(24,90); f[Y0:Y1,X0:X1]=(r*(1-m)+col*m).round().clip(0,255).astype(np.uint8)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()

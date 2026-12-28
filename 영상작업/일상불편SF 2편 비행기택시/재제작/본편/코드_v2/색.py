# 색.py 입력 출력 [세기 0~1] [따뜻함] : 1·5·7번과 같은 노출·대비·색으로. 어두운 곳은 깊게, 하늘은 흰색으로 날아가지 않게, 살짝 따뜻하게
import sys,subprocess,cv2,numpy as np
i,o=sys.argv[1:3]; k=float(sys.argv[3]) if len(sys.argv)>3 else 1; w_=float(sys.argv[4]) if len(sys.argv)>4 else 1; t=np.arange(256.)
from numpy import interp
px=[0,20,45,100,150,200,230,247,255]; py=[0,5,18,71,124,179,212,229,236]
def smooth(y): return np.convolve(np.pad(y,8,mode="edge"),np.hanning(19)[1:-1]/np.hanning(19)[1:-1].sum(),"valid")
C=t+(smooth(interp(t,px,py))-t)*k; C[0]=0; m=np.clip(t/160,0,1)
L=[(C-4.5*w_*m).clip(0,255),C-1.6*w_*m,(C+2.*w_*m).clip(0,255)]; L=[np.maximum.accumulate(l) for l in L]
s=lambda f:np.stack([np.interp(f[...,c].astype(np.float32),t,L[c]) for c in range(3)],-1)
if i.endswith(".png"): cv2.imencode(".png",s(cv2.imdecode(np.fromfile(i,np.uint8),1)).round().astype(np.uint8))[1].tofile(o); sys.exit()
T=[np.round(l).astype(np.uint8) for l in L]
g=subprocess.Popen(["ffmpeg","-v","error","-i",i,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=-1); p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","11","-preset","fast","-pix_fmt","yuv420p",o],stdin=-1); rn=np.random.default_rng(1); U=[l.astype(np.float32) for l in L]
while 1:
    b=g.stdout.read(720*1280*3)
    if len(b)<720*1280*3: break
    f=np.frombuffer(b,np.uint8).reshape(1280,720,3); d=rn.random((1280,720,1),np.float32)-.5; p.stdin.write((np.stack([U[c][f[...,c]] for c in range(3)],-1)+d).round().clip(0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()

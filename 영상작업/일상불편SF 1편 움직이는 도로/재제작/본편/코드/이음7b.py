# -*- coding: utf-8 -*-
"""이음7.py와 같고, 이음매에서 바닥·차의 잔무늬가 한 번에 바뀌는 것까지 없앤다: A 끝 장과 B 첫 장의 세밀한 차이를 B의 움직임을 따라 옮기며 14장에 걸쳐 푼다. python 이음7b.py A B 결과"""
import sys,subprocess,cv2,numpy as np
def L(n): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",n,"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(-1,1280,720,3)
A,B=L(sys.argv[1]),L(sys.argv[2]); q=lambda a,b:np.abs(a.astype(np.float32)-b).mean()
print("A끝-1→A끝 %.2f  A끝→B0 %.2f  B0→B1 %.2f  B1→B2 %.2f B2→B3 %.2f"%(q(A[-2],A[-1]),q(A[-1],B[0]),q(B[0],B[1]),q(B[1],B[2]),q(B[2],B[3])))
g=lambda i:cv2.cvtColor(i,6); y,x=np.mgrid[0:1280,0:720].astype(np.float32); N=14
D=A[-1].astype(np.float32)-B[1].astype(np.float32); low=cv2.GaussianBlur(D,(0,0),45); G=D.mean((0,1)); dis=cv2.DISOpticalFlow_create(1)
out=list(A)
for i,b in enumerate(B):
    if not i: continue
    f=b.astype(np.float32); t=max(0,1-(i-1)/40); base=low*t+G*(1-t)
    if i<=N:
        fl=dis.calc(g(b),g(A[-1]),None); fl=cv2.GaussianBlur(fl,(0,0),4); w=cv2.remap(A[-1].astype(np.float32),x+fl[...,0],y+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        r=w-(f+base); ok=np.exp(-(cv2.GaussianBlur(np.abs(r).mean(2),(0,0),5)/14)**2)[...,None]; k=.5+.5*np.cos(np.pi*i/(N+1)); base=base+r*ok*k
    out.append(np.clip(f+base,0,255).astype(np.uint8))
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","slow","-pix_fmt","yuv420p",sys.argv[3]],stdin=subprocess.PIPE)
for f in out: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print("차",[round(float(q(out[i],out[i+1])),2) for i in range(34,62)])
cv2.imencode(".jpg",np.hstack([out[i][560:1160,0:420] for i in(39,40,41,43,46,50)]))[1].tofile("../로그/join.jpg")

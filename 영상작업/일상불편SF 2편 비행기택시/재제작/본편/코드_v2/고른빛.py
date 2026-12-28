# 질감 영상이 네 프레임마다 출렁이는 것을 없앤다. python 고른빛.py 영상 밑그림폴더 출력
# ① 넓은 밝기·색은 밑그림을 따른다 ② 자잘한 질감은 밑그림의 정확한 움직임을 따라 앞뒤 4프레임과 고르게 섞는다(멈춘 곳은 멈춘 채, 움직이는 곳은 움직임을 따라). 프레임 수·속도 그대로
import sys,subprocess,cv2,numpy as np
i,d,o=sys.argv[1:4]; w,h=720,1280; K=4
F=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",i,"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(-1,h,w,3); N=len(F)
B=[cv2.imdecode(np.fromfile("%s/%03d.png"%(d,n),np.uint8),1) for n in range(N)]; X=[]
for f,b in zip(F,B): e=cv2.GaussianBlur(cv2.resize(b.astype(np.float32)-f,(90,160),interpolation=3),(0,0),2.5); X.append((f+cv2.resize(e,(w,h),interpolation=2)).clip(0,255).astype(np.float32))
D=cv2.DISOpticalFlow_create(1); g=[cv2.cvtColor(cv2.resize(b,(w//2,h//2),interpolation=3),6) for b in B]; gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","slow","-pix_fmt","yuv420p",o],stdin=subprocess.PIPE)
for n in range(N):
    s=X[n].copy(); W=np.ones((h,w,1),np.float32); b0=B[n].astype(np.float32)
    for k in range(-K,K+1):
        m=n+k
        if k==0 or not 0<=m<N: continue
        if cv2.absdiff(g[n],g[m]).max()<3: x=X[m]; b=B[m].astype(np.float32)
        else:
            fl=cv2.resize(D.calc(g[n],g[m],None),(w,h))*2; mx,my=gx+fl[...,0],gy+fl[...,1]; x=cv2.remap(X[m],mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); b=cv2.remap(B[m],mx,my,1,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        a=np.exp(-(cv2.GaussianBlur(np.abs(b-b0).max(2),(0,0),1.5)/9)**2)*np.exp(-(cv2.GaussianBlur(np.abs(x-X[n]).max(2),(0,0),1.5)/28)**2); a=a[...,None]; s+=x*a; W+=a
    r=s/W; p.stdin.write((r+ (r-cv2.GaussianBlur(r,(0,0),1.2))*.35).clip(0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()

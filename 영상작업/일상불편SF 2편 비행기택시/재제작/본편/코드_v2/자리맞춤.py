# 자리맞춤.py 영상 밑그림폴더 출력 [밑그림 섞기 0~1] : 질감 단계에서 생긴 미세한 자리 떨림을 밑그림의 정확한 자리로 되돌린다
import sys,subprocess,cv2,numpy as np
i,d,o=sys.argv[1:4]; mix=float(sys.argv[4]) if len(sys.argv)>4 else .3; w,h=720,1280; D=cv2.DISOpticalFlow_create(2); gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); c=cv2.VideoCapture(i); n=0
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","fast","-pix_fmt","yuv420p",o],stdin=-1)
while 1:
    k,f=c.read()
    if not k: break
    b=cv2.imdecode(np.fromfile("%s/%03d.png"%(d,n),np.uint8),1); g=lambda x:cv2.GaussianBlur(cv2.cvtColor(x,6),(0,0),1)
    fl=D.calc(g(b),g(f),None); fl=cv2.GaussianBlur(np.stack([cv2.medianBlur(fl[...,j],5) for j in (0,1)],-1),(0,0),2.5).clip(-6,6)
    x=cv2.remap(f,gx+fl[...,0],gy+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); p.stdin.write((x*(1-mix)+b*mix).round().clip(0,255).astype(np.uint8).tobytes()); n+=1
p.stdin.close(); p.wait()

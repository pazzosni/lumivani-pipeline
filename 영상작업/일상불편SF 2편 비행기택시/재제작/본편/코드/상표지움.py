# 1번: 주머니의 빨간 상표 조각은 옷 색으로, 앞사람 가방의 흰 무늬는 가방 색으로. python 상표지움.py 입력 출력
import sys,subprocess,cv2,numpy as np
i,o=sys.argv[1:3]; w,h=720,1280
F=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",i,"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(-1,h,w,3)
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","slow","-pix_fmt","yuv420p",o],stdin=subprocess.PIPE)
for n,f in enumerate(F):
    f=f.copy(); hs=cv2.cvtColor(f,40); H,S,V=[hs[...,k].astype(int) for k in range(3)]; ol=((H>22)&(H<52)&(S>45)&(V<150)).astype(np.float32); near=cv2.blur(ol,(41,41)); red=(((H<9)|(H>168))&(S>110)&(V>70)).astype(np.uint8)
    c,l,st,_=cv2.connectedComponentsWithStats(red); m=np.zeros((h,w),np.uint8); a=0
    for k in range(1,c):
        x,y,bw,bh,ar=st[k]
        if 6<=ar<260 and 560<y<800 and bw<22 and bh<30 and near[y+bh//2,x+bw//2]>.45: m[l==k]=1; a+=1
    b=np.zeros((h,w),np.uint8); lo=cv2.medianBlur(f,31).astype(int); wh=((f.min(2)>np.minimum(lo.max(2)+38,140))&(lo.max(2)<70)).astype(np.uint8); b[560:720,215:345]=wh[560:720,215:345]
    c,l,st,_=cv2.connectedComponentsWithStats(b)
    for k in range(1,c):
        x,y,bw,bh,ar=st[k]
        if n>22 or ar>160 or y+bh>672 or x<222 or near[y+bh//2,x+bw//2]>.2: b[l==k]=0
    m=cv2.dilate(m|b,np.ones((7,7),np.uint8))
    if m.any(): f=cv2.inpaint(f,m,5,cv2.INPAINT_TELEA)
    if n%8==0: print(n,a,int(b.sum()))
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()

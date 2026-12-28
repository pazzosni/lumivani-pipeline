import cv2,numpy as np,subprocess
from align import rd
F=rd("F.png"); A=cv2.imread("car_a.png",0); z=cv2.dilate((A>0).astype(np.uint8),np.ones((3,3)))>0
for n in("백화점","호텔","골목"):
    c,e,b=[rd(f"../{n}/{f}.png") for f in("차_있음","빈배경","가방_닫힘")]; d=np.abs(c.astype(int)-e).max(2); d[z]=0; g=np.abs(b.astype(int)-e).max(2); ys,xs=np.where(d>3); gy,gx=np.where(g>0)
    print(n,c.shape,e.shape,b.shape,"차 안쪽 다른 픽셀",int((c[A==255]!=F[A==255]).any(1).sum()),"| 차 밖 차이(>3) x",xs.min(),xs.max(),"y",ys.min(),ys.max(),"| 가방 x",gx.min(),gx.max(),"y",gy.min(),gy.max())
    r=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"../{n}/변신.mp4","-vf","scale=270:480","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout,np.uint8).reshape(-1,480,270).astype(float); m=np.abs(np.diff(r,axis=0)).mean((1,2)); l=r[:,400:470,:100].mean((1,2)); print("  장",len(r),"큰 변화 장",np.argsort(m)[-4:],m.max().round(1),"앞바닥 밝기 변화 최대",np.abs(np.diff(l)).max().round(2))

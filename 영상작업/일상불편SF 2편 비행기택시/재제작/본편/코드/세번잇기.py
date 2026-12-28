"""3번: 탑승(80장)과 문 닫힘(57장)을 잇는다. 이음 앞 40장 동안 밝기·색을 천천히 맞추고, 문 손잡이 옆 가는 줄을 지운다."""
import cv2,numpy as np,subprocess
def rd(fn):
    c=cv2.VideoCapture(fn); F=[]
    while True:
        ok,f=c.read()
        if not ok: return F
        F.append(f)
A=rd("_작업/폄/c3g_fast_s301_폄.mp4"); B=rd("_작업/폄/3b_g.mp4"); lo=lambda f:cv2.resize(cv2.GaussianBlur(cv2.resize(f,(90,160),interpolation=3).astype(np.float32),(0,0),9),(720,1280)); d=lo(B[0])-lo(A[80]); print("색 차이",np.abs(d).mean().round(2),np.abs(A[80].astype(float)-B[0]).mean().round(2),len(A),len(B)); hit=0
for n in range(len(B)):
    g=cv2.cvtColor(B[n],6); bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,np.ones((1,11),np.uint8)); y0,y1=612,690; m=((bh>14).astype(np.uint8))[y0:y1]; c,l,st,_=cv2.connectedComponentsWithStats(m); k=np.zeros_like(g)
    for i in range(1,c):
        x,y,w,h,a=st[i]
        if w<=6 and 8<=h<=62 and y>1 and y+h<y1-y0-1 and 200<x<560 and g[y0+y:y0+y+h,x-14:x-6].mean()>95: k[y0:y1][l==i]=255; hit+=1
    if k.any(): B[n]=cv2.inpaint(B[n],cv2.dilate(k,np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA)
print("지운 줄",hit); O=[]
for n in range(80): w=max(0,min(1,(n-38)/42)); w=w*w*(3-2*w); O.append((A[n]+d*w).round().clip(0,255).astype(np.uint8))
O+=B; p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","10","-pix_fmt","yuv420p","_작업/폄/c3_g.mp4"],stdin=subprocess.PIPE)
for f in O: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print(len(O))

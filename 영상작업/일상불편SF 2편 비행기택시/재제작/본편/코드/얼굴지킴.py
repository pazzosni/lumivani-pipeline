"""박자펴기가 사람 가장자리를 끌고 간 것을 막는다: 창밖만 편 영상을 쓰고 사람과 그 둘레는 원본. python 얼굴지킴.py 원본 편것 출력"""
import sys,cv2,numpy as np,subprocess
def rd(fn):
    c=cv2.VideoCapture(fn); F=[]
    while True:
        ok,f=c.read()
        if not ok: return F
        F.append(f)
a,b,o=sys.argv[1:4]; A=rd(a); B=rd(b); H,W=A[0].shape[:2]
# 창 안쪽 네모에서 사람(머리·얼굴·어깨) 다각형을 넉넉히 뺀다
m=np.zeros((H,W),np.float32); cv2.rectangle(m,(178,336),(612,712),1,-1)
cv2.fillPoly(m,[np.int32([(0,440),(200,440),(290,480),(330,560),(345,640),(345,730),(0,730)])],0)
m=cv2.GaussianBlur(m,(0,0),9)[...,None]
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","%dx%d"%(W,H),"-r","30","-i","-","-c:v","libx264","-crf","10","-pix_fmt","yuv420p",o],stdin=subprocess.PIPE)
for n,(x,y) in enumerate(zip(A,B)):                                          # 창틀 검은색이 창밖으로 튄 자리도 원본으로
    gx,gy=cv2.cvtColor(x,6).astype(int),cv2.cvtColor(y,6).astype(int); k=((gy<85)&(gx-gy>28)).astype(np.uint8); k[:425]=0; k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); k[m[...,0]<.02]=0
    q=m
    if k.any(): q=m*(1-cv2.GaussianBlur(cv2.dilate(k,np.ones((31,31),np.uint8)).astype(np.float32),(0,0),4)[...,None]); print(n,int(k.sum()),end=' / ')
    p.stdin.write((x*(1-q)+y*q).round().clip(0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()

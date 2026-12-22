"""조립본 컷별(30fps) 동작 시작~끝: 구역 안 광학흐름이 최대의 12%를 넘는 첫~마지막 순간. 팝업·흔들림 없는 구역"""
import cv2,numpy as np
from cuts_v3 import CUTS
B={"A":(.0,.1,.95,.6),"B":(.1,.1,.95,.55),"C":(.1,.1,1,.6),"D":(.05,.1,.95,.55),"E":(0,.05,1,.7),"F":(.1,.5,1,1),"G":(.2,.4,.8,.8),"H":(.1,.3,.9,.6),"1":(.1,.27,.58,.52),"2":(.05,.1,.95,.6),"3":(.12,.2,.9,.55),"4":(.1,.2,.9,.55),"5":(.1,.3,.9,.7),"6":(.05,.2,.8,.5),"7":(.05,.1,.8,.5),"8":(.4,.2,.95,.5),"9":(.05,.05,.8,.5)}
for i,c in enumerate(CUTS):
    v=cv2.VideoCapture(f"_build_v3/c{i}.mp4"); G=[]
    while 1:
        ok,f=v.read()
        if not ok: break
        h,w=f.shape[:2]; x0,y0,x1,y1=B[c["id"]]; G.append(cv2.resize(cv2.cvtColor(f[int(y0*h):int(y1*h),int(x0*w):int(x1*w)],cv2.COLOR_BGR2GRAY),None,fx=.25,fy=.25))
    M=[]
    for a,b in zip(G,G[2:]): m=np.linalg.norm(cv2.calcOpticalFlowFarneback(a,b,None,.5,4,15,3,5,1.1,0),axis=2)*4; M.append(np.sort(m.ravel())[-m.size//10:].mean())
    M=np.array(M); s=6 if c["id"] in "68" else 2; k=np.where(M[s:]>max(6,M[s:].max()*.12))[0]+s
    print(c["id"],f"{len(G)/30:.2f}초",(f"움직임 {k[0]/30:.2f}~{(k[-1]+2)/30:.2f}" if len(k) else "정지"),"최대",round(float(M[s:].max()),1),np.round(M,0).astype(int).tolist())

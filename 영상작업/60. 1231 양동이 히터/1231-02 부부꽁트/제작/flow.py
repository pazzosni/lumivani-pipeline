# 컷의 장면별 움직임(1080 너비 기준 px, 상위 5% 평균): flow.py 컷...
import cv2,sys,numpy as np
for k in sys.argv[1:]:
    c=cv2.VideoCapture(f"_build/k_{k}.mp4");g=[]
    while 1:
        r,f=c.read()
        if not r: break
        g.append(cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(360,640)))
    o=[]
    for a,b in zip(g,g[1:]):
        m=np.linalg.norm(cv2.calcOpticalFlowFarneback(a,b,None,.5,4,21,3,5,1.1,0),axis=2)*3;o.append(np.sort(m.ravel())[-m.size//20:].mean())
    print(k," ".join("%.1f"%x for x in o))

# 영상별 평균 움직임(px/장)과 거의 멈춘 장(3 미만) 비율: mean.py 파일...
import cv2,sys,os,numpy as np
for p in sys.argv[1:]:
    c=cv2.VideoCapture(p);g=[]
    while 1:
        r,f=c.read()
        if not r: break
        g.append(cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(360,640)))
    o=[]
    for a,b in zip(g,g[1:]):
        m=np.linalg.norm(cv2.calcOpticalFlowFarneback(a,b,None,.5,4,21,3,5,1.1,0),axis=2)*3;o.append(np.sort(m.ravel())[-m.size//20:].mean())
    o=np.array(o);print("%-12s 평균 %5.1f  가운데값 %5.1f  멈춤 %3d%%  %d장"%(os.path.basename(p),o.mean(),np.median(o),(o<3).mean()*100,len(g)))

# -*- coding: utf-8 -*-
"""영상 안 네모 부분이 첫 프레임에서 몇 화소 움직였는지 잰다. python 흔들림.py 영상 이름=x,y,w,h ..."""
import sys,cv2,numpy as np
c=cv2.VideoCapture(sys.argv[1]); F=[]
while 1:
    ok,f=c.read()
    if not ok: break
    F.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32))
for a in sys.argv[2:]:
    n,b=a.split("="); x,y,w,h=map(int,b.split(",")); W=cv2.createHanningWindow((w,h),cv2.CV_32F)
    r=[cv2.phaseCorrelate(F[0][y:y+h,x:x+w],f[y:y+h,x:x+w],W)[0] for f in F[::5]]
    print(n,"가로"," ".join("%.1f"%p[0] for p in r)); print(n,"세로"," ".join("%.1f"%p[1] for p in r))

# -*- coding: utf-8 -*-
"""이웃 프레임 사이 이동을 더해 누적 이동량(화소)을 잰다. python 이동.py 영상 이름=x,y,w,h ..."""
import sys,subprocess,cv2,numpy as np
F=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout,np.uint8).reshape(-1,1280,720).astype(np.float32)
for a in sys.argv[2:]:
    n,b=a.split("="); x,y,w,h=map(int,b.split(",")); W=cv2.createHanningWindow((w,h),cv2.CV_32F)
    P=[f[y:y+h,x:x+w] for f in F]; v=np.array([cv2.phaseCorrelate(P[i],P[i+1],W)[0] for i in range(len(P)-1)]); c=v.cumsum(0)
    print(n,"누적 가로"," ".join("%.0f"%c[i,0] for i in range(7,80,9)),"| 세로 %.0f"%c[-1,1],"| 프레임당 가로 최소 %.1f 최대 %.1f"%(v[:,0].min(),v[:,0].max()))

# 클립을 n장씩 건너 한 장에: strip.py 출력 간격 클립...
import sys, cv2, numpy as np
R=[]
for f in sys.argv[3:]:
    c=cv2.VideoCapture(f); F=[]
    while 1:
        ok,x=c.read()
        if not ok: break
        F.append(x)
    r=[cv2.resize(F[i],(216,384)) for i in np.linspace(0,len(F)-1,int(sys.argv[2])).astype(int)]; cv2.putText(r[0],f.split("/")[-1],(4,16),0,.5,(0,255,255),1); R.append(np.hstack(r))
cv2.imencode(".jpg",np.vstack(R))[1].tofile(sys.argv[1])

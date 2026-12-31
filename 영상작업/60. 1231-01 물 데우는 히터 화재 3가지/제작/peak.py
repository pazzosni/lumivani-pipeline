# 움직임이 가장 큰 곳의 연속 10장 + 프레임별 움직임 크기. peak.py 출력 클립...
import sys, cv2, numpy as np
R=[]
for f in sys.argv[2:]:
    c=cv2.VideoCapture(f); F=[]
    while 1:
        ok,x=c.read()
        if not ok: break
        F.append(x)
    G=[cv2.cvtColor(cv2.resize(x,(180,320)),6) for x in F]; D=[]
    for a,b in zip(G,G[1:]):
        w=np.linalg.norm(cv2.calcOpticalFlowFarneback(a,b,None,.5,3,15,3,5,1.2,0),axis=2); D.append(np.percentile(w,97)*4)
    k=int(np.clip(np.argmax(D)-5,0,len(F)-10)); print(f.split("/")[-1],k," ".join("%.1f"%d for d in D))
    r=[cv2.resize(x[60:960],(230,288)) for x in F[k:k+10]]; cv2.putText(r[0],f.split("/")[-1],(4,16),0,.5,(0,255,255),1); R.append(np.hstack(r))
cv2.imencode(".jpg",np.vstack(R))[1].tofile(sys.argv[1])

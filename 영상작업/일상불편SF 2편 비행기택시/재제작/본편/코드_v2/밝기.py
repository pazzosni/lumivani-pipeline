# 밝기.py 영상… : 각 영상 가운데 여러 장의 밝기 백분위(5/25/50/75/95)와 색(Lab a,b) 평균
import sys,cv2,numpy as np
for f in sys.argv[1:]:
    c=cv2.VideoCapture(f); N=int(c.get(7)); X=[]
    for n in np.linspace(2,N-3,8).astype(int): c.set(1,int(n)); X.append(cv2.resize(c.read()[1],(180,320),interpolation=3))
    X=np.stack(X).reshape(-1,1,3); L=cv2.cvtColor(X,6).ravel(); q=cv2.cvtColor(X,cv2.COLOR_BGR2LAB).reshape(-1,3).astype(float); print(f.split("/")[-1],np.percentile(L,(1,5,25,50,75,95)).round().astype(int),"Lab",q.mean(0).round(1),"어두운곳 b",q[L<90,2].mean().round(1),"밝은곳 b",q[L>170,2].mean().round(1))

# 움직임검사와 같은 잣대로 어느 프레임이 튀는지
import sys,cv2,numpy as np
D=cv2.DISOpticalFlow_create(2); c=cv2.VideoCapture(sys.argv[1]); G=[]
while 1:
    o,f=c.read()
    if not o: break
    G.append(cv2.resize(cv2.cvtColor(f,6),(360,640),interpolation=3))
m=np.array([np.linalg.norm(D.calc(a,b,None),axis=2).mean() for a,b in zip(G,G[1:])]); print(" ".join("%d:%.2f"%(i+1,v) for i,v in enumerate(m)))

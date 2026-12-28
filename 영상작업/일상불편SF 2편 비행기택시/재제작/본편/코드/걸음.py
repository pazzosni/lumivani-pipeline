"""프레임별 이동량(움직임검사와 같은 자)과, 가장 크게 움직인 곳의 중심. python 걸음.py 영상"""
import sys,cv2,numpy as np
D=cv2.DISOpticalFlow_create(2); c=cv2.VideoCapture(sys.argv[1]); G=[]
while 1:
    o,f=c.read()
    if not o: break
    G.append(cv2.resize(cv2.cvtColor(f,6),(360,640),interpolation=3))
v=[];w=[];md=[]
for i in range(len(G)-1):
    F=D.calc(G[i],G[i+1],None); m=np.linalg.norm(F,axis=2); s=m[::4,::4]; r=np.sort(s.ravel()); v.append(r[-len(r)//6:].mean()); t=r[-len(r)//6]; y,x=np.nonzero(s>=t); w.append((int(x.mean()*4),int(y.mean()*4))); md.append(np.median(s))
print("큰쪽"," ".join("%.2f"%a for a in v)); print("가운데"," ".join("%.2f"%a for a in md)); print(w[::6])

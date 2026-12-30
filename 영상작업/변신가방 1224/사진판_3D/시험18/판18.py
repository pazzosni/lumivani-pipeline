"""python 판18.py 결과.jpg 폴더 폭 칸수 "목록" [x0,y0,x1,y1 (0~1)]"""
import cv2,numpy as np,sys
o,d,w,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); F=eval(sys.argv[5]); c=[float(v) for v in sys.argv[6].split(',')] if len(sys.argv)>6 else [0,0,1,1]; T=[]
for f in F:
    a=cv2.imdecode(np.fromfile(f'{d}/{f:04d}.png','u1'),1); h_,w_=a.shape[:2]; a=a[int(c[1]*h_):int(c[3]*h_),int(c[0]*w_):int(c[2]*w_)]; a=cv2.resize(a,(w,round(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(a,f'{f:04d}',(5,18),0,.5,(0,0,255),2,cv2.LINE_AA); T.append(a)
T+=[np.zeros_like(T[0])]*((-len(T))%n); cv2.imencode('.jpg',np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]),[1,92])[1].tofile(o); print(o,len(F),'칸')

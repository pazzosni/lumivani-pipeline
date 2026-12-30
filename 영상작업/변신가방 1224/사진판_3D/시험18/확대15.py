"""python 확대15.py 결과.jpg 칸폭 파일:x0,y0,x1,y1 ..."""
import sys,cv2,numpy as np
o,w=sys.argv[1],int(sys.argv[2]); T=[]
for q in sys.argv[3:]:
    p,b=q.rsplit(':',1); x0,y0,x1,y1=map(int,b.split(',')); a=cv2.imdecode(np.fromfile(p,'u1'),1)[y0:y1,x0:x1]; a=cv2.resize(a,(w,round(w*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_CUBIC); cv2.putText(a,p[-8:-4],(5,24),0,.8,(0,0,255),2); T.append(a)
h=max(t.shape[0] for t in T); cv2.imencode('.jpg',np.hstack([np.vstack([t,np.zeros((h-t.shape[0],w,3),'u1')]) for t in T]),[1,93])[1].tofile(o)

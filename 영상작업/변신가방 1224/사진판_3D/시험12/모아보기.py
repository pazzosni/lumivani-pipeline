# python 모아보기.py 결과.jpg 폭 칸수 파일...
import sys,cv2,numpy as np,os
o,w,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=[]
for p in sys.argv[4:]:
    a=cv2.imdecode(np.fromfile(p,'u1'),1); a=cv2.resize(a,(w,round(w*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(a,os.path.basename(p)[:-4],(5,20),0,.55,(0,0,255),2); r.append(a)
r+=[r[0]*0]*(-len(r)%n); cv2.imencode('.jpg',np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]))[1].tofile(o)

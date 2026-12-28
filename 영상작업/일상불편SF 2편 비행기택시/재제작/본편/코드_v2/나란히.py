"""나란히.py 결과.jpg 높이 그림/영상@프레임 ..."""
import sys,cv2,numpy as np
def rd(a):
    if "@" in a:
        f,n=a.rsplit("@",1); c=cv2.VideoCapture(f); 
        for _ in range(int(n)+1): o,x=c.read()
        return x
    return cv2.imdecode(np.fromfile(a,np.uint8),1)
h=int(sys.argv[2]); L=[rd(a) for a in sys.argv[3:]]; L=[cv2.resize(x,(round(x.shape[1]*h/x.shape[0]),h),interpolation=3) for x in L]; cv2.imencode(".jpg",np.hstack(L),[1,93])[1].tofile(sys.argv[1])

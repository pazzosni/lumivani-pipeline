"""python sheet.py 결과.jpg 너비 그림..."""
import cv2,sys,numpy as np
w=int(sys.argv[2]); r=[]
for f in sys.argv[3:]:
    m=cv2.imdecode(np.fromfile(f,np.uint8),1); r.append(cv2.copyMakeBorder(cv2.resize(m,(w,w*m.shape[0]//m.shape[1]),interpolation=cv2.INTER_AREA),0,0,0,6,0,value=(255,255,255)))
cv2.imencode(".jpg",np.hstack(r),[1,92])[1].tofile(sys.argv[1])

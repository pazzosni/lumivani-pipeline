"""크게.py out.jpg x y w h 칸너비 열수 장... : 완성 장(hd12g)의 같은 자리를 잘라 나란히"""
import cv2,numpy as np,sys
import os; D=os.environ.get('D','hd12g')
o,x,y,w,h,cw,n=sys.argv[1],*map(int,sys.argv[2:8]); C=[]
for f in sys.argv[8:]:
    t=cv2.imdecode(np.fromfile(f'{D}/{int(f):04d}.png','u1'),1)[y:y+h,x:x+w]; t=cv2.resize(t,(cw,h*cw//w),interpolation=cv2.INTER_AREA); cv2.putText(t,f,(5,24),0,.7,(0,0,255),2); C.append(t)
C+=[C[0]*0]*(-len(C)%n); cv2.imencode('.jpg',np.vstack([np.hstack(C[i:i+n]) for i in range(0,len(C),n)]),[1,92])[1].tofile(o)

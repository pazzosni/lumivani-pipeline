import cv2,sys,numpy as np
from align import rd,wr
F=rd("F.png").astype(float); a=cv2.imread("car_a.png",0)[...,None]/255.
for f in sys.argv[1:]: wr(f.replace("_맞춤","_임시차"),(F*a+rd(f)*(1-a)).astype(np.uint8))

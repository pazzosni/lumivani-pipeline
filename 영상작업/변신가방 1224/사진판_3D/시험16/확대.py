# python 확대.py 결과.jpg 배율 "장,x,y,w,h" ...  위 hd11(바탕) / 아래 hd12t(합성)
import sys,cv2,numpy as np
r=[]
for s in sys.argv[3:]:
    f,x,y,w,h=map(int,s.split(','))
    c=[cv2.imread(f"{d}/{f:04d}.png")[y:y+h,x:x+w] for d in('hd11','hd12t')]; r.append(cv2.resize(np.vstack(c),(440,round(440*2*h/w)),interpolation=cv2.INTER_NEAREST))
cv2.imwrite(sys.argv[1],np.hstack(r))

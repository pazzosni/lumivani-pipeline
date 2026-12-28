from 움직임 import *
rd2=lambda f: cv2.imdecode(np.fromfile(pa(f),np.uint8),1); wr=lambda f,i: cv2.imencode(".png",i)[1].tofile(pa(f))
reg("그림/3_in_03.png","그림/3_a_w_01.png","그림/3_맞춤.png"); a=rd2("그림/3_a_w_01.png"); q=rd2("그림/3_맞춤.png"); M=np.zeros(a.shape[:2],np.uint8)
cv2.fillPoly(M,[np.int32([[285,628],[524,640],[524,1000],[560,1240],[240,1240],[240,1000],[285,990]])],255); w=cv2.GaussianBlur(M,(0,0),5)[...,None]/255.; wr("그림/3_탄뒤.png",(a*(1-w)+q*w).astype(np.uint8))

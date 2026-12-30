"""위 끔, 아래 켬. 숫자는 두 그림의 평균 차이와 눈에 띄게 다른 넓이(%)"""
import cv2,numpy as np
P=[('N',199),('B',170),('R',240),('A',300),('H',48),('D',300),('W',300),('S',48),('P',199),('P',79),('V',79),('V',560)]
rd=lambda c,o,f:cv2.imdecode(np.fromfile(f'용어쌍/{c}_{o}/{f:04d}.png','u1'),1)
C=[]
for c,f in P:
    a,b=rd(c,'끔',f),rd(c,'켬',f); d=np.abs(a.astype(int)-b).max(2); g=cv2.GaussianBlur(d.astype('f4'),(0,0),3)
    print(c,f,a.shape,'평균차 %.2f'%d.mean(),'다른넓이 %.1f%%'%((g>8).mean()*100),'최대 %d'%g.max())
    t=np.vstack([cv2.resize(x,(360,640),interpolation=cv2.INTER_AREA) for x in(a,b)]); 
    cv2.putText(t,f'{c} {f} OFF',(8,28),0,.8,(255,255,255),2); cv2.putText(t,f'{c} {f} ON',(8,668),0,.8,(255,255,255),2); C.append(t)
cv2.imencode('.jpg',np.vstack([np.hstack(C[:6]),np.hstack(C[6:])]),[1,92])[1].tofile('용어쌍.jpg')

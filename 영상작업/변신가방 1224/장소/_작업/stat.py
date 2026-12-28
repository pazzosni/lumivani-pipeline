# 렌더 프레임의 알파가 어디까지 퍼지는지(그림자), 유리에 무엇이 비치는지 확인
import cv2,numpy as np
R="../../사진판_3D/frames/"
bg=np.full((1155,1392,3),(200,120,255),float)
o=[]
for i in (12,40,75,110,130,150,170,180):
    r=cv2.imdecode(np.fromfile(R+f"{i:04d}.png",np.uint8),-1).astype(float); a=r[...,3:]/255; o.append(cv2.resize((r[...,:3]*a+bg*(1-a)).astype(np.uint8),(620,514),interpolation=cv2.INTER_AREA)); print(i,r.shape,"알파 최소",r[...,3].min(),"0.5% 초과 비율",(r[...,3]>2).mean().round(3))
cv2.imwrite("x.png",np.vstack([np.hstack(o[:4]),np.hstack(o[4:])]))

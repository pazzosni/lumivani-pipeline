# -*- coding: utf-8 -*-
"""3번 첫 그림: 끝 그림(mEnd_04)에서 받침 자리만 맞춘 편집본으로 바꾼다. 나머지 화소는 끝 그림 그대로."""
import cv2, numpy as np
rd=lambda f:cv2.imdecode(np.fromfile(f,np.uint8),1)
o=rd("../그림/mEnd_04.png"); L=rd("../로그/al_2.png"); R=rd("../로그/al_1.png"); k=864/1100
def mask(p):
    m=np.zeros(o.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32([[x*k,y*k+730] for x,y in p])],255)
    y=np.clip((np.arange(m.shape[0])-870)/20.,0,1)[:,None]
    return (cv2.GaussianBlur(m,(0,0),7)*(1-y)+cv2.GaussianBlur(m,(0,0),1.6)*y)[...,None]/255.
ml=mask([(130,30),(185,25),(328,70),(334,190),(352,282),(270,322),(206,362),(78,336),(148,290),(130,200)])
mr=mask([(670,170),(955,155),(985,330),(1000,335),(900,402),(786,494),(585,462),(676,378)])
a=o*(1-ml)+L*ml; a=a*(1-mr)+R*mr
a=np.clip(a+.5,0,255).astype(np.uint8); d=np.abs(a.astype(int)-o).max(2)>0; print("바뀐 화소 %.1f%%"%(d.mean()*100))
cv2.imencode(".png",a)[1].tofile("../그림/c3_a.png")
c=lambda i:cv2.resize(i[730:1190],(1100,586),interpolation=3); cv2.imencode(".jpg",np.vstack([c(o),c(a)]))[1].tofile("../로그/c3_a.jpg")

# 닫힌 문 그림: 문 뒤에 있던 창문 자리에 왼쪽 창문과 같은 고무 테와 유리를 넣는다
from 움직임 import *
a=cv2.imdecode(np.fromfile(pa("그림/3_닫힘밑.png"),np.uint8),1).astype(np.float32); k=4
q=np.float32([(480,549),(605,557),(605,684),(480,689)]); g=a[541:684,8:164][:,::-1]; h,w=g.shape[:2]
M=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),q); gl=cv2.warpPerspective(g,M,(720,1280),borderMode=cv2.BORDER_REPLICATE)
def rr(ex):                                                          # 모서리가 둥근 창문 모양
    m=np.zeros((1280,720),np.uint8); c=q.mean(0); p=q+np.sign(q-c)*(ex-7); cv2.fillConvexPoly(m,(p*16).round().astype(np.int32),255,cv2.LINE_AA,4); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))); return cv2.GaussianBlur(m,(0,0),.7)[...,None]/255.
o,i,e=rr(9),rr(0),rr(6); yy=np.linspace(0,1,1280)[:,None,None]
a=a*(1-o)+np.float32([34,33,32])*o; a=a*(1-e)+np.float32([27,26,26])*e; a=a*(1-i)+gl*i
cv2.imencode(".png",a.clip(0,255).astype(np.uint8))[1].tofile(pa("그림/3_닫힘창.png"))

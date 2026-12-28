# 7번 끝 모습: 막 떠오른 비행기 창밖(활주로가 아래로 멀어지고 지평선이 기운다)을 계산해 밑그림을 만든다
import numpy as np, cv2, sys
from scipy.ndimage import gaussian_filter as gf
from PIL import Image
W,H=1024,896; f=623*1024/440; h=float(sys.argv[1]) if len(sys.argv)>1 else 13; tl=np.radians(6.5); rng=np.random.default_rng(3)
def nz(x,y,s,sd): n=gf(np.random.default_rng(sd).random((512,512)).astype(np.float32),1.2,mode="wrap"); n=(n-n.mean())/n.std(); return cv2.remap(n,((x/s)%512).astype(np.float32),((y/s)%512).astype(np.float32),1,borderMode=cv2.BORDER_WRAP)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); cx,cy=W/2,H*.20; u=(X-cx)*np.cos(tl)-(Y-cy)*np.sin(tl)*-1; v=(Y-cy)*np.cos(tl)-(X-cx)*np.sin(tl)
d=h*f/np.maximum(v,.5); x=u*d/f; o=np.zeros((H,W,3),np.float32); o[:]=(206,211,215)
g=np.stack([92+0*d,112+0*d,62+0*d],-1)+(nz(x,d,.5,1)*7+nz(x,d,4,2)*9)[...,None]
def band(a,b,c): 
    global g; m=np.clip((d-a)/(.003*d+.02),0,1)*np.clip((b-d)/(.003*d+.02),0,1); g=g*(1-m[...,None])+np.float32(c)*m[...,None]
band(11,42,(118,118,116)); g+=((d>11)&(d<42))[...,None]*(nz(x,d,1.2,5)*4+nz(x*.02,d,.6,6)*4)[...,None]
band(12.5,13.4,(215,215,210)); band(39.6,40.5,(215,215,210)); m=((x%50)<30); s=g.copy(); band(26,26.9,(215,215,210)); g=np.where(m[...,None],g,s); band(75,86,(126,126,122))
hz=np.clip(d/900,0,1)[...,None]**.7; g=g*(1-hz)+np.float32((178,186,188))*hz
gm=(v>f*h/2500)[...,None]; o=np.where(gm,g,o); tt=np.minimum(420*1.0,1e9); vb=h*f/420; vt=vb-(11+3*nz(u*.6,u*0,1,8))*f/420; t=(v<vb)&(v>vt); o[t]=(62,76,58)+nz(X,Y,2,9)[t][:,None]*8
Image.fromarray(o.clip(0,255).astype(np.uint8)).save("틀/7_창.png")

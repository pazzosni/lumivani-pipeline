# 그림 손질: 통 속 공 9→8개, 엑스레이 원 두 개 붙이기, 응급실 문 종이 지우기
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
def fill(a,mask,n=1500):
    a=a.astype(np.float32).copy(); m=mask; ys,xs=np.nonzero(m); y0,y1,x0,x1=ys.min()-2,ys.max()+3,xs.min()-2,xs.max()+3; b=a[y0:y1,x0:x1]; k=m[y0:y1,x0:x1]; ring=~k; b[k]=b[ring].mean(0)
    for _ in range(n): q=(np.roll(b,1,0)+np.roll(b,-1,0)+np.roll(b,1,1)+np.roll(b,-1,1))/4; b[k]=q[k]
    b[k]+=np.random.default_rng(1).normal(0,2.5,(k.sum(),1)); a[y0:y1,x0:x1]=b; return np.clip(a,0,255).astype(np.uint8)
def disc(sh,x,y,r): Y,X=np.ogrid[:sh[0],:sh[1]]; return (X-x)**2+(Y-y)**2<=r*r
rd=lambda n:np.asarray(Image.open(f'후보/{n}.png').convert('RGB'))
t=rd('tin_07'); Image.fromarray(fill(t,disc(t.shape,375,981,75))).save('그림/tin.png')
e=rd('er_03'); m=np.zeros(e.shape[:2],bool); m[604:666,204:250]=1; Image.fromarray(fill(e,m)).save('그림/er.png')
x=rd('xray_01'); a=fill(fill(x,disc(x.shape,371.5,723,27)),disc(x.shape,434.5,693,27)); im=Image.fromarray(a); S=4; o=Image.new('L',(im.width*S,im.height*S),0); d=ImageDraw.Draw(o)
for cx,cy in ((375,722),(414,705)): d.ellipse([(cx-20.5)*S,(cy-20.5)*S,(cx+20.5)*S,(cy+20.5)*S],fill=255)
o=o.resize(im.size,Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8)); im.paste((255,253,244),(0,0),o); im.save('그림/xray.png')
A=[Image.open(f'그림/{n}.png').convert('RGB') for n in ('tin','xray','er')]; s=Image.new('RGB',(768*3,700)); [s.paste(i.crop((0,y,768,y+700)),(768*k,0)) for k,(i,y) in enumerate(zip(A,(620,400,330)))]; s.save('preview/fix.png')
r=Image.open('그림/room.png').crop((120,340,650,800)); r=r.point(lambda v:min(255,v*2)); r.save('preview/tv.png')

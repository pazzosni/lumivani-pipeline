# s6 그림: 바니가 쥔 플러그에서 목도리 밑까지 전선 하나를 그린다
from PIL import Image, ImageDraw, ImageFilter
im=Image.open("후보/r6d_03.png").convert("RGB");s=im.width/300;S=4
p=[(79,340),(84,394),(128,372),(137,268)]
B=lambda t:tuple(sum(c*q[k] for c,q in zip(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3),p))*s for k in(0,1))
def lay(w,col,dx=0,dy=0,bl=0):
    m=Image.new("L",(im.width*S,im.height*S),0);d=ImageDraw.Draw(m)
    for i in range(400):
        x,y=B(i/399);r=w*S/2;d.ellipse(((x+dx)*S-r,(y+dy)*S-r,(x+dx)*S+r,(y+dy)*S+r),fill=255)
    m=m.resize(im.size,Image.LANCZOS)
    return m.filter(ImageFilter.GaussianBlur(bl)) if bl else m
sc=im.copy()
im.paste((150,120,105),mask=lay(9,0,5,5,5).point(lambda v:int(v*.45)))
im.paste((20,20,22),mask=lay(9.5,0)); im.paste((78,80,84),mask=lay(2.2,0,-1.8,-1.2,.7))
# 목도리는 전선 위로: 목도리 아래 가장자리 위쪽은 원본으로 되돌림
import numpy as np
a=np.asarray(sc).astype(int);tl=(a[...,1]>a[...,0]+18)&(a[...,2]>a[...,0]+10);yy=np.arange(im.height)[:,None];tl&=(yy>235*s)&(yy<340*s)
im.paste(sc,mask=Image.fromarray((tl*255).astype("uint8")).filter(ImageFilter.GaussianBlur(.8)))
im.save("그림/s6.png")

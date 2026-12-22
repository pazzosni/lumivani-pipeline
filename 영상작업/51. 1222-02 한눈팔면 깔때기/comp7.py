import numpy as np
from PIL import Image, ImageFilter, ImageDraw
L=lambda p: Image.open(p).convert("RGB")
c=L("crop_cone.png"); out=[]
C=np.asarray(c).astype(int)
for n in (1,2,4,6):
    e=L(f"후보/k7e_0{n}.png"); E=np.asarray(e).astype(int)
    s=L("후보/k7s_01.png"); S=np.asarray(s).astype(int)
    d=np.abs(C-E).mean(2)   # 참고용
    out.append(e)
    m=np.asarray(Image.fromarray((np.abs(C-S).mean(2)>22).astype(np.uint8)*255).filter(ImageFilter.MedianFilter(9)))
g=Image.new("RGB",(4*480,840)); 
for i,x in enumerate([c,L("후보/k7e_01.png"),L("후보/k7e_06.png"),Image.fromarray(m).convert("RGB")]): g.paste(x.resize((480,840)),(i*480,0))
g.save("preview/c7.jpg")

# C1(c1b_02) 구석 의자 — 손으로 잰 의자 모양(1080x1920) → RGBA 레이어 glow_c1.png
# 흰 벽 위에서도 보이게: 넓은 주황빛 번짐(반경 ~40) + 가까운 노란 빛 + 두꺼운(10px) 밝은 노란 선 + 바깥 얇은 주황 선
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
W,H=1080,1920
m=Image.new("L",(W,H),0); d=ImageDraw.Draw(m)
d.rounded_rectangle((60,888,258,938),radius=14,fill=255)
d.rectangle((62,936,80,1092),fill=255); d.rectangle((234,936,251,1092),fill=255)
d.rounded_rectangle((14,1088,254,1114),radius=8,fill=255)
d.polygon([(22,1112),(44,1112),(40,1352),(24,1352)],fill=255)
d.polygon([(205,1112),(228,1112),(226,1350),(210,1350)],fill=255)
d.rectangle((60,1112,76,1292),fill=255); d.rectangle((231,1112,248,1282),fill=255)
d.rectangle((40,1198,208,1214),fill=255)
A=lambda im:np.asarray(im,float)/255
inner=m.filter(ImageFilter.MaxFilter(3)); big=m.filter(ImageFilter.MaxFilter(21)); big2=m.filter(ImageFilter.MaxFilter(27))
core=A(ImageChops.subtract(big,inner)); edge=A(ImageChops.subtract(big2,big))
ring=ImageChops.subtract(big2,inner)
wide=np.minimum(1,A(ring.filter(ImageFilter.GaussianBlur(36)))*2.6)*.8
near=np.minimum(1,A(ring.filter(ImageFilter.GaussianBlur(10)))*1.7)*.95
ins=A(m)
layers=[(wide,(255,170,0)),(near,(255,214,30)),(edge,(235,120,0)),(core,(255,246,120))]
rgb=np.zeros((H,W,3)); al=np.zeros((H,W))
for a,c in layers:
    a=a*(1-ins)                      # 의자 나무는 그대로 보이게
    rgb=rgb*(1-a[...,None])+np.array(c,float)[None,None,:]*a[...,None]; al=al+a*(1-al)
rgb=np.where(al[...,None]>0,rgb/np.maximum(al[...,None],1e-6)*1,0)
# 위의 합성은 '앞 레이어 위에 덮기' — 색은 rgb(미리 곱한 값)/al
im=Image.fromarray(np.dstack([np.clip(rgb,0,255),al*255]).astype(np.uint8),"RGBA")
bb=im.getbbox(); im.crop(bb).save(sys.argv[1]+"/glow_c1.png"); print(bb)

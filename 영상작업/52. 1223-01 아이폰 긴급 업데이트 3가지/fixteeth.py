# 훅 v2 그림 흠 직접 고치기 → 1223-01_k1..k4.png
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, shutil
S=4
def mask(size,poly,blur):
    m=Image.new("L",(size[0]*S,size[1]*S),0); ImageDraw.Draw(m).polygon([(x*S,y*S) for x,y in poly],fill=255); return m.resize(size,Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
# 이빨
im=Image.open("후보_훅v2/k1k_05.png").convert("RGB"); z=lambda P:[(320+x/8,700+y/8) for x,y in P]
for P in ([(225,560),(290,565),(352,655),(300,676),(262,688),(236,684)],[(700,655),(760,570),(825,560),(822,686),(800,688),(760,676)]):
    im.paste(Image.new("RGB",im.size,(6,0,1)),(0,0),mask(im.size,z(P),.7))
im.save("1223-01_k2.png"); im.crop((320,700,460,810)).resize((700,550),Image.LANCZOS).save("preview/tooth_b.png")
# 여섯째 손가락
im=Image.open("후보_훅v2/k2j_01.png").convert("RGB"); a=np.asarray(im).astype(float)
top=a[545:562,165:195].mean((0,1)); bot=a[655:668,150:172].mean((0,1)); print(top,bot)
f=a.copy(); y=np.clip((np.arange(a.shape[0])-560)/100,0,1)[:,None,None]; f[:]=top*(1-y)+bot*y
P=[(146,560),(200,566),(219,572),(232,590),(243,618),(254,650),(268,690),(240,676),(200,656),(138,648),(140,600)]
im.paste(Image.fromarray(f.astype(np.uint8)),(0,0),mask(im.size,P,1.2)); im.save("1223-01_k3.png"); im.crop((60,440,400,800)).resize((1020,1080),Image.LANCZOS).save("preview/finger_b.png")
shutil.copy("후보_훅v2/k1j_02.png","1223-01_k1.png"); shutil.copy("후보_훅v2/k3L_01.png","1223-01_k4.png")

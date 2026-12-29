# 판.py 결과.jpg 폭 칸수 그림... : 나란히 보기
import sys
from PIL import Image, ImageDraw
o,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]
ims=[Image.open(f).convert("RGB") for f in fs]; ims=[i.resize((w,round(i.height*w/i.width)),3) for i in ims]
h=max(i.height for i in ims); r=-(-len(ims)//c); S=Image.new("RGB",(w*c,h*r)); d=ImageDraw.Draw(S)
for n,i in enumerate(ims):
    x,y=n%c*w,n//c*h; S.paste(i,(x,y)); d.text((x+6,y+6),fs[n].replace("\\","/").split("/")[-1],fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
S.save(o,quality=90)

# -*- coding: utf-8 -*-
"""썸네일: v4 콘 그림(도로 콘 쓴 루미 + 바니). 글자는 인스타 격자에서 안 잘리는 y 240~1680 안, 반전(회색 남편)은 넣지 않음"""
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920; im=Image.open("v_c_e.png").convert("RGB"); k=1.02; im=im.resize((round(W*k),round(H*k)),Image.LANCZOS)
im=im.crop((70,120,70+W,120+H)) if False else im.crop((round(W*(k-1)*.3),round(H*(k-1)*.3),round(W*(k-1)*.3)+W,round(H*(k-1)*.3)+H)); o=im.convert("RGBA")
s=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(s)
for y in range(1180,H): d.line((0,y,W,y),fill=(0,0,0,int(150*min(1,(y-1180)/260))))
o.alpha_composite(s); d=ImageDraw.Draw(o); F=r"..\fonts\Inter-ExtraBold.otf"
for t,y,c,z in (("HE KEPT",1390,"white",150),("LOOKING.",1545,(255,214,0),170)):
    f=ImageFont.truetype(F,z); d.text((W/2,y),t,font=f,fill=c,anchor="mm",stroke_width=12,stroke_fill=(0,0,0))
o.convert("RGB").save("preview/thumb_v4.jpg",quality=93)

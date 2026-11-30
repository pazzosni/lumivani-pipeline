import sys, os
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); names=sys.argv[1:]
f=ImageFont.truetype(os.path.join(D,'..','fonts','Inter-Bold.otf'),20); w,h=512,917; cols=min(5,len(names)); rows=(len(names)+cols-1)//cols
s=Image.new('RGB',(w*cols,h*rows))
for i,n in enumerate(names):
    im=Image.open(f'{D}/1118-01_{n}.jpg').resize((w,h)); d=ImageDraw.Draw(im)
    for v in range(250,2752,250):
        y=v*h/2752; d.line((0,y,w,y),fill=(255,255,0),width=1); d.text((2,y+1),str(v),font=f,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
    for v in range(250,1536,250):
        x=v*w/1536; d.line((x,0,x,h),fill=(0,255,255),width=1); d.text((x+2,2),str(v),font=f,fill=(0,255,255),stroke_width=2,stroke_fill=(0,0,0))
    d.text((w-90,h-30),n,font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0)); s.paste(im,((i%cols)*w,(i//cols)*h))
s.save(f'{D}/_grid.jpg',quality=85)

import sys,glob
from PIL import Image,ImageDraw
# python sheet.py 출력 열수 폭 파일...
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=[y for x in sys.argv[4:] for y in sorted(glob.glob(x))]
I=[Image.open(x).convert("RGB") for x in f]; h=max(i.height*w//i.width for i in I); g=Image.new("RGB",(w*c,h*((len(I)+c-1)//c)))
import os
for k,i in enumerate(I):
    i=i.resize((w,i.height*w//i.width),Image.LANCZOS); ImageDraw.Draw(i).text((4,h-24),os.path.splitext(os.path.basename(f[k]))[0],fill="lime",font_size=18,stroke_width=2,stroke_fill="black"); g.paste(i,(k%c*w,k//c*h))
g.save(o,quality=88)

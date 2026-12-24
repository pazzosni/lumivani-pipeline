# 후보 그림 모아 보기: sheet.py 나갈jpg 칸수 너비 이름...
import sys,glob
from PIL import Image,ImageDraw
F=[f for n in sys.argv[4:] for f in sorted(glob.glob(f"후보/{n}_[0-9]*.png"))]; c=int(sys.argv[2]); w=int(sys.argv[3]); h=w*16//9
S=Image.new("RGB",(c*w,-(-len(F)//c)*h))
for i,f in enumerate(F):
    a=Image.open(f).convert("RGB").resize((w,h)); ImageDraw.Draw(a).text((6,4),f[3:-4],fill=(255,255,0),stroke_width=3,stroke_fill=(0,0,0),font_size=26); S.paste(a,(i%c*w,i//c*h))
S.save(sys.argv[1],quality=88)

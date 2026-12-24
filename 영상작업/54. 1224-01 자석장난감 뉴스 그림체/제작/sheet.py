"""후보 모아 보기: sheet.py 결과.jpg 칸너비 칸수 이름들(앞부분)  — 큰 눈금은 원본 100px"""
import sys,os,glob
from PIL import Image,ImageDraw,ImageFont
o,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=[f for k in sys.argv[4:] for f in sorted(glob.glob(f"후보/{k}_[0-9][0-9].png"))]
ims=[]
for f in fs:
    im=Image.open(f).convert("RGB"); k=w/im.width; q=im.resize((w,round(im.height*k))); d=ImageDraw.Draw(q)
    if "g" in os.environ.get("GRID",""):
        for v in range(0,im.width,100): d.line([(v*k,0),(v*k,q.height)],(255,0,255)); d.text((v*k+2,0),str(v),(0,0,0))
        for v in range(0,im.height,100): d.line([(0,v*k),(w,v*k)],(255,0,255)); d.text((0,v*k),str(v),(0,0,0))
    d.text((6,14),os.path.basename(f)[:-4],(255,255,0),ImageFont.truetype("arial.ttf",22),stroke_width=3,stroke_fill=(0,0,0)); ims.append(q)
h=max(i.height for i in ims); s=Image.new("RGB",(c*w,-(-len(ims)//c)*h))
for i,q in enumerate(ims): s.paste(q,(i%c*w,i//c*h))
s.save(o,quality=85)

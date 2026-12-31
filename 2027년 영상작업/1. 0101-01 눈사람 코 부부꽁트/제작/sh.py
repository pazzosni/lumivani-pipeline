# 후보 그림 모아 보기: sh.py 출력.jpg 이름,이름 [너비]
import sys,os,glob
from PIL import Image,ImageDraw
w=int(sys.argv[3]) if len(sys.argv)>3 else 260; R=[]
for n in sys.argv[2].split(","):
    R.append(sorted(glob.glob(f"후보/{n}_[0-9][0-9].png")) or glob.glob(f"그림/{n}.png"))
c=max(map(len,R)); h=int(w*16/9)
o=Image.new("RGB",(c*w,len(R)*h))
for y,r in enumerate(R):
    for x,f in enumerate(r): o.paste(Image.open(f).convert("RGB").resize((w,h)),(x*w,y*h)); ImageDraw.Draw(o).text((x*w+4,y*h+4),os.path.basename(f),fill="red")
o.save("preview/"+sys.argv[1],quality=88)

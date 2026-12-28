import sys
from PIL import Image
# 보기.py 출력 폭 파일:x0,y0,x1,y1 ...
o,W=sys.argv[1],int(sys.argv[2]); r=[]
for a in sys.argv[3:]:
    f,b=a.rsplit(":",1); m=Image.open(f).convert("RGB").crop(tuple(map(int,b.split(",")))); r.append(m.resize((W,W*m.height//m.width),Image.LANCZOS))
s=Image.new("RGB",(W,sum(m.height for m in r))); y=0
for m in r: s.paste(m,(0,y)); y+=m.height
s.save(o,quality=93)

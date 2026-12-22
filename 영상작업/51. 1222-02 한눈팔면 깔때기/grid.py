import sys,glob,os
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); out=sys.argv[1]; tw=int(sys.argv[2]); cols=int(sys.argv[3]); fs=[]
for p in sys.argv[4:]: fs+=sorted(glob.glob(os.path.join(H,p)))
T=[]
for f in fs:
    i=Image.open(f).convert("RGB"); i=i.resize((tw,int(i.height*tw/i.width))); ImageDraw.Draw(i).text((5,5),os.path.basename(f),fill="red",stroke_width=2,stroke_fill="white",font_size=22); T.append(i)
h=max(t.height for t in T); g=Image.new("RGB",(tw*cols,h*((len(T)+cols-1)//cols)),"white")
for n,t in enumerate(T): g.paste(t,(n%cols*tw,n//cols*h))
g.save(os.path.join(H,"preview",out),quality=88)

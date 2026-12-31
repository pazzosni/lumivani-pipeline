import sys,glob
from PIL import Image,ImageDraw
fs=[f for a in sys.argv[3:] for f in sorted(glob.glob(a))]; c=int(sys.argv[2]); w=300; h=533
o=Image.new("RGB",(c*w,-(-len(fs)//c)*h))
for i,f in enumerate(fs):
    im=Image.open(f).convert("RGB").resize((w,h)); ImageDraw.Draw(im).text((6,6),f.split("/")[-1].split("\\")[-1],(255,255,0)); o.paste(im,(i%c*w,i//c*h))
o.save(sys.argv[1],quality=88)

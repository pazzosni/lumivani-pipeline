import sys,json
from PIL import Image
F=json.load(open('final.json',encoding='utf-8')); ns=[n for n in F if n[:2] in sys.argv[1].split(',')]
o=Image.new('RGB',(1000*len(ns),1350))
for i,n in enumerate(ns):
    f=F[n]; a=Image.open(f"완성원본/{n}.png").convert('RGB'); cx=f['x']*2+832; y=f['y']*2
    o.paste(a.crop((cx-500,y+60,cx+500,y+860)),(i*1000,0)); o.paste(a.resize((1000,439)),(i*1000,820))
o.save(sys.argv[2],quality=92)

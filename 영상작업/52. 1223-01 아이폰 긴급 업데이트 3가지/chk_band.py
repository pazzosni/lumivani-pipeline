import sys,glob
from PIL import Image
n,y0,y1=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); step=int(sys.argv[4]) if len(sys.argv)>4 else 2
fs=sorted(glob.glob(f'_chk/{n}/*'))[::step]
ims=[]
for f in fs:
  im=Image.open(f);w,h=im.size;c=im.crop((0,int(h*y0),w,int(h*y1)));ims.append(c.resize((480,int(480*c.height/w))))
iw,ih=ims[0].size;cols=4;rows=(len(ims)+cols-1)//cols
g=Image.new('RGB',(iw*cols,ih*rows))
for i,im in enumerate(ims):g.paste(im,((i%cols)*iw,(i//cols)*ih))
g.save(f'preview/chk_{n}_band.jpg');print(len(ims))

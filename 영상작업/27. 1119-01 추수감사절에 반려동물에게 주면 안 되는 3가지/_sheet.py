# 사용: python3 _sheet.py [분]  → 최근 N분(기본 30) 다운로드 중 아직 저장 안 한 그림을 한 장(_cands.jpg)에 크기와 함께 모아 보여 줌
import sys, os, glob, time
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); DL=os.path.expanduser('~/mnt/Downloads'); mins=float(sys.argv[1]) if len(sys.argv)>1 else 30
have={os.path.getsize(f) for f in glob.glob(D+'/1119-01_*.jpg')+glob.glob(D+'/delete/*.jpg')}
fs=sorted([f for f in glob.glob(DL+'/*.tmp')+glob.glob(DL+'/*_2K.jpg') if os.path.getmtime(f)>time.time()-mins*60 and os.path.getsize(f) not in have], key=os.path.getmtime)
w=384; h=688; n=len(fs); cols=min(4,max(1,n)); rows=(n+cols-1)//cols
s=Image.new('RGB',(w*cols,(h+36)*rows),(30,30,30)); d=ImageDraw.Draw(s); f=ImageFont.truetype(os.path.join(D,'..','fonts','Inter-Bold.otf'),26)
for i,p in enumerate(fs):
    im=Image.open(p); x=(i%cols)*w; y=(i//cols)*(h+36)
    s.paste(im.resize((w,h)),(x,y+36)); d.text((x+8,y+4),f"{os.path.getsize(p)} {im.size[0]}x{im.size[1]}",font=f,fill=(255,221,51))
s.save(os.path.join(D,'_cands.jpg'),quality=88); print([os.path.getsize(p) for p in fs])

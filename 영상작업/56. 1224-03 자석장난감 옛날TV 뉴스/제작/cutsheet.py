import numpy as np
from PIL import Image,ImageDraw,ImageFont
from fixpics import fill,disc
x=np.asarray(Image.open('그림/xray.png').convert('RGB')); Image.fromarray(fill(x,disc(x.shape,168,957,14))).save('그림/xray.png')
Y,X=np.mgrid[0:1360,0:768]; m=(np.clip(1.04-((abs((X-372)/217.))**6+(abs((Y-571)/160.))**6),0,.08)/.08*255).astype(np.uint8); Image.fromarray(m).save('그림/tvmask.png')
an=Image.open('그림/anchor.png').convert('RGB'); room=Image.open('그림/room.png').convert('RGB'); t=an.crop((0,200,768,768)).resize((436,322)); o=room.copy(); o.paste(t,(154,410)); room=Image.composite(o,room,Image.fromarray(m)); room.save('preview/tvroom.png')
C=[("1  켜지는 TV",room),("1  공이 달라붙는 순간",'clump'),("2  앵커",'anchor'),("2  리콜된 공 8개",'balls8'),("3  창고",'warehouse'),("4  공 두 개",'two'),("5  엑스레이",'xray'),("6  크리스마스이브 거실",'fire'),("7  장난감 찾기",'label'),("8  치우기",'tin'),("9  응급실",'er')]
w,h=360,638; S=Image.new('RGB',(6*w,2*(h+44)),(0,0,0)); d=ImageDraw.Draw(S); f=ImageFont.truetype('malgunbd.ttf',24)
for i,(n,p) in enumerate(C):
    a=p if not isinstance(p,str) else Image.open(f'그림/{p}.png').convert('RGB'); x,y=i%6*w,i//6*(h+44); S.paste(a.resize((w-6,h)),(x+3,y+40)); d.text((x+8,y+4),n,(255,255,255),f)
S.save('preview/컷모음.jpg',quality=88)

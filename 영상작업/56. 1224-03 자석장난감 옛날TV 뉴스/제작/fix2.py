# 새 그림 손질: 구급차 상표·글자 지우기, 손에 든 휴대폰을 아래로 내려 TV 앞에 합성
import numpy as np, shutil
from PIL import Image, ImageFilter
from scipy import ndimage as nd
from fixpics import fill, disc
rd=lambda n:np.asarray(Image.open(f'후보/{n}.png').convert('RGB')); sv=lambda a,n:Image.fromarray(a).save(f'그림/{n}.png')
e=rd('er2_04')
for x0,y0,x1,y1 in ((698,895,725,922),(303,795,347,820),(693,937,734,961),(93,817,112,852),(669,867,719,886),(602,777,622,799)): m=np.zeros(e.shape[:2],bool); m[y0:y1,x0:x1]=1; e=fill(e,m)
sv(e,'er')
import os
if not os.path.exists('그림/room0.png'): shutil.copy2('그림/room.png','그림/room0.png')
r0=np.asarray(Image.open('그림/room0.png').convert('RGB')); g=lambda a:a.astype(float).mean(2)[330:900,60:700]
for n in ('room2_02','room2_01','pov_02'):
    b=g(rd(n)); a=g(r0); best=min((np.abs(np.roll(np.roll(b,dy,0),dx,1)[:200,20:-20]-a[:200,20:-20]).mean(),dy,dx) for dy in range(-8,9) for dx in range(-8,9)); print(n,best)
sv(rd('room2_02'),'room')
from PIL import ImageDraw
p=rd('pov_02'); d=np.abs(p.astype(int)-r0).sum(2); K=lambda f:(lambda z:(f(ImageDraw.Draw(z)),np.asarray(z)>127)[1])(Image.new('L',(768,1360),0))
loose=K(lambda q:q.polygon([(275,850),(236,838),(205,850),(185,900),(160,940),(125,1030),(110,1130),(105,1220),(560,1220),(585,1130),(585,860),(520,860)],255)); inner=K(lambda q:q.polygon([(275,900),(240,880),(215,925),(180,985),(150,1050),(142,1130),(140,1220),(500,1220),(500,1150),(300,1140)],255)); ph=K(lambda q:q.rounded_rectangle([261,617,525,1151],50,255))
m=nd.binary_opening(nd.binary_closing((d>38)&loose,iterations=2),iterations=2); m=nd.binary_fill_holes(m|inner)|ph; l,n=nd.label(m); m=l==np.argmax(np.bincount(l.ravel())[1:])+1; m&=~K(lambda q:q.rectangle([420,1165,768,1360],255))|inner
im=Image.fromarray(np.dstack([p,(nd.gaussian_filter(nd.binary_erosion(m).astype(float),1.2)*255).astype(np.uint8)])); o=Image.fromarray(np.roll(np.roll(r0,-7,0),2,1)).convert('RGBA'); s=Image.new('RGBA',o.size); K_=1.45; q=im.resize((round(768*K_),round(1360*K_)),Image.LANCZOS); s.paste(q,(round(392-392*K_),round(803-617*K_))); o.alpha_composite(s); o=o.convert('RGB'); o.save('그림/pov.png')
import shutil as sh
for a,b in (('phone_02','phone'),('search_03','search')): sh.copy2(f'후보/{a}.png',f'그림/{b}.png')
Y,X=np.mgrid[0:1360,0:768]; t=(np.clip(1.04-((abs((X-374)/217.))**6+(abs((Y-564)/160.))**6),0,.08)/.08*255).astype(np.uint8); Image.fromarray(t).save('그림/tvmask.png'); o.crop((60,560,708,1360)).save('preview/c3.png')

# -*- coding: utf-8 -*-
"""공항 변신 장면에 사람을 넣는다: Ap_01의 사람을 모든 장면 그림에 같은 자리로 붙이고, 물체(손으로 잡은 윤곽)가 가린 곳은 그대로 둔다"""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as gf, binary_dilation as bd
rd=lambda n:np.asarray(Image.open("../공항/%s.png"%n).convert("RGB").resize((768,1344),3)).astype(float)
CAR=[(95,480),(95,330),(130,260),(195,222),(195,180),(240,166),(275,190),(350,155),(410,102),(480,72),(600,60),(760,58),(870,71),(920,92),(960,135),(995,174),(1090,172),(1092,215),(1065,228),(1130,245),(1163,280),(1172,330),(1168,480)]
P={"B":[[(258,85),(978,85),(1003,240),(1003,480),(258,480)],[(980,270),(1095,228),(1155,240),(1234,400),(1185,480),(980,480)],[(160,216),(268,242),(268,480),(92,480),(75,400)]],
"C":[CAR],"D":[CAR],"B2":[CAR,[(85,480),(83,255),(130,215),(210,200),(280,225),(280,480)],[(960,235),(1060,212),(1187,300),(1165,480),(960,480)]]}
A,Ap=rd("A_m"),rd("Ap_01"); reg=np.zeros(A.shape[:2],bool); reg[560:725,235:700]=1
ppl=bd(gf(np.abs(Ap-A).mean(-1),2)>9,iterations=7)&reg
for n in ("A","B","B2","C","D","E"):
    X=rd(n+"_m"); im=Image.new("L",(768*2,1344*2)); dr=ImageDraw.Draw(im)
    for p in P.get(n,[]): dr.polygon([(256+x,1080+y) for x,y in p],fill=255)
    occ=np.asarray(im.resize((768,1344),3))/255.; k=(gf(ppl.astype(float),1.0)*(1-occ))[...,None]
    Image.fromarray((X*(1-k)+Ap*k).round().clip(0,255).astype("uint8")).save("../공항/%s_v2.png"%n)

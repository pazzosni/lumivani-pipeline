"""v1 틀로 빈 배경만 그린다(집·땅·활주로 자리 잡기용). 결과는 _작업_v2/bg_컷.png"""
import sys,os; sys.path.insert(0,"코드"); import 장면 as J
from PIL import Image; import numpy as np
C={"4a":J.CAM["4a"],"3":J.CAM["3"],"2":dict(eye=(-3.6,-8.6,1.35),look=(.1,0,2.55),hfov=43),"6a":dict(eye=(-3.3,-9.3,1.5),look=(.45,0,2.55),hfov=50),"6b":J.CAM["6b"]}
for k,c in C.items():
    s=J.S(); s.bg=True
    if k[0]=="6": J.apron(s); J.trees(s)
    else: J.street(s)
    a=J.render(s,"_작업_v2/bg_%s.png"%k,w=864,h=1536,**c); f=(a/255.)**.62*1.12; Image.fromarray((f.clip(0,1)*255).astype(np.uint8)).save("_작업_v2/bg_%s.png"%k); print(k)

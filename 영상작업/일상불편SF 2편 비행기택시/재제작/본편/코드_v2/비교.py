# 비교.py : 확인판_v2에서 바로 뽑아 비교그림_N번.jpg (위: 새 장면 처음·가운데·끝, 아래: 합격한 1·5·7번)
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
v=cv2.VideoCapture("확인판_v2.mp4"); F=ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf",26)
def g(n): v.set(1,n); return Image.fromarray(cv2.resize(v.read()[1],(540,960),interpolation=3)[...,::-1])
def row(L,t):
    im=Image.new("RGB",(540*3+20,1000),"white"); d=ImageDraw.Draw(im); d.text((8,4),t,(0,0,0),F)
    for i,n in enumerate(L): im.paste(g(n),(550*i,40))
    return im
ref=row([40,501,744],"합격한 1번 · 5번 · 7번")
for k,s,n in (("2",81,81),("3",162,137),("4앞",299,81),("4뒤",380,81),("6앞",542,81),("6뒤",623,81),("8",785,81)):
    a=row([s+4,s+n//2,s+n-5],"새로 만든 %s번: 처음 · 가운데 · 끝"%k.replace("앞","번 앞").replace("뒤","번 뒤").replace("번번","번") if k[-1] not in "앞뒤" else "새로 만든 %s번 %s 장면: 처음 · 가운데 · 끝"%(k[0],k[1])); o=Image.new("RGB",(a.width,2000),"white"); o.paste(a,(0,0)); o.paste(ref,(0,1000)); o.save("비교그림_%s번%s.jpg"%(k[0],"_"+k[1] if len(k)>1 else ""),quality=90)

# -*- coding: utf-8 -*-
"""python 확인판.py 장소 : 그림 3장 + 변신.mp4 에서 뽑은 8장 → ../확인판_장소.jpg"""
import sys,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from align import rd
n=sys.argv[1]; ft=ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf",26); W=520; T=[0.3,1.3,2.0,2.8,3.8,4.6,5.4,7.4]
def cell(m,t,w):
    m=Image.fromarray(m[...,::-1]).resize((w,w*m.shape[0]//m.shape[1]),Image.LANCZOS); o=Image.new("RGB",(w+8,m.height+42),"white"); o.paste(m,(4,38)); ImageDraw.Draw(o).text((8,2),t,font=ft,fill="black"); return o
a=[cell(rd(f"../{n}/{f}.png"),f,W) for f in("차_있음","빈배경","가방_닫힘")]
def fr(t): b=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",f"../{n}/변신.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout; return np.frombuffer(b,np.uint8).reshape(1920,1080,3)
b=[cell(fr(t),f"변신 {t}초",W*3//4-2) for t in T]
S=Image.new("RGB",(max(3*(W+8),4*b[0].width),a[0].height+2*b[0].height),"white")
for i,c in enumerate(a): S.paste(c,(i*(W+8),0))
for i,c in enumerate(b): S.paste(c,(i%4*c.width,a[0].height+i//4*c.height))
S.save(f"../확인판_{n}.jpg",quality=92); print(S.size)

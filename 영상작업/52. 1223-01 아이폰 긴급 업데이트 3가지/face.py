import sys,subprocess,os
from PIL import Image,ImageDraw
import numpy as np
# python face.py 클립 x0 y0 x1 y1 칸폭 열수 [간격] : 원본 프레임 얼굴 확대
n=sys.argv[1]; b=list(map(float,sys.argv[2:6])); w=int(sys.argv[6]); c=int(sys.argv[7]); st=int(sys.argv[8]) if len(sys.argv)>8 else 1
p=n if n.endswith("mp4") else f"후보v2/{n}.mp4"; raw=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-vf","scale=720:1280","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,1280,720,3)[::st]; T=[]
for i,f in enumerate(F):
    t=Image.fromarray(f).crop((int(b[0]*720),int(b[1]*1280),int(b[2]*720),int(b[3]*1280))); t=t.resize((w,t.height*w//t.width),Image.LANCZOS); ImageDraw.Draw(t).text((3,1),str(i*st),fill="lime",font_size=20,stroke_width=2,stroke_fill="black"); T.append(t)
h=T[0].height; G=Image.new("RGB",(w*c,h*((len(T)+c-1)//c)))
for i,t in enumerate(T): G.paste(t,(i%c*w,i//c*h))
G.save(f"preview/face_{os.path.basename(n).replace('.mp4','')}.jpg",quality=88)

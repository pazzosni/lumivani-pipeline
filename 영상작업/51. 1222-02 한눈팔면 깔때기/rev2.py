"""조립본 검수: 초당 15장, 구간별 격자 → preview\rev2_*.jpg"""
import subprocess,sys
from PIL import Image,ImageDraw
from cuts_v2 import CUTS
p="final/1222-02_final_v2.mp4"; w,h=216,384
raw=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-vf",f"fps=15,scale={w}:{h}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
F=[Image.frombytes("RGB",(w,h),raw[i:i+w*h*3]) for i in range(0,len(raw),w*h*3)]; N=40
for k in range(0,len(F),N):
    T=F[k:k+N]; g=Image.new("RGB",(w*10,h*4))
    for i,t in enumerate(T): ImageDraw.Draw(t).text((4,2),f"{(k+i)/15:.2f}",fill="red",font_size=22,stroke_width=2,stroke_fill="white"); g.paste(t,(i%10*w,i//10*h))
    g.save(f"preview/rev2_{k//N}.jpg",quality=85)
print(len(F))

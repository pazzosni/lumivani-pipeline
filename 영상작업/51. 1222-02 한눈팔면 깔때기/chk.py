"""검수: python chk.py v8_01 [x0 y0 x1 y1] → 초당 8장 전체 격자 + 얼굴 확대 격자"""
import sys,os,subprocess
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); n=sys.argv[1]; b=list(map(float,sys.argv[2:6])) or [0,.1,1,.6]
raw=subprocess.run(["ffmpeg","-loglevel","error","-i",os.path.join(H,"후보영상",n+".mp4"),"-vf","fps=8,scale=720:1280","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
F=[Image.frombytes("RGB",(720,1280),raw[i:i+720*1280*3]) for i in range(0,len(raw),720*1280*3)]
def grid(T,c,out):
    w,h=T[0].size; g=Image.new("RGB",(w*c,h*((len(T)+c-1)//c)))
    for i,t in enumerate(T): ImageDraw.Draw(t).text((4,2),f"{i/8:.2f}",fill="red",font_size=20,stroke_width=2,stroke_fill="white"); g.paste(t,(i%c*w,i//c*h))
    g.save(os.path.join(H,"preview",out),quality=85)
grid([f.resize((190,338)) for f in F],9,f"chk_{n}_a.jpg"); bx=(int(b[0]*720),int(b[1]*1280),int(b[2]*720),int(b[3]*1280)); k=330/(bx[2]-bx[0])
grid([f.crop(bx).resize((330,int((bx[3]-bx[1])*k))) for f in F],6,f"chk_{n}_f.jpg"); print(len(F))

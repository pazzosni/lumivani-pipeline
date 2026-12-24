# 클립마다 고르게 8장씩: clipsheet.py 나갈jpg 이름 이름 ...
import sys, subprocess, io, json
from PIL import Image, ImageDraw
R=[]
for n in sys.argv[2:]:
    p=f"후보v2/{n}.mp4"; r=subprocess.run(["ffmpeg","-v","error","-i",p,"-vf","scale=270:480","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout; z=270*480*3; N=len(r)//z; R.append((n,N,[Image.frombytes("RGB",(270,480),r[k*z:k*z+z]) for k in [round(i*(N-1)/7) for i in range(8)]]))
S=Image.new("RGB",(2160,480*len(R)))
for j,(n,N,F) in enumerate(R):
    for i,a in enumerate(F): S.paste(a,(i*270,j*480))
    ImageDraw.Draw(S).text((8,j*480+8),f"{n} {N}f",fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0),font_size=28)
S.save(sys.argv[1],quality=88)

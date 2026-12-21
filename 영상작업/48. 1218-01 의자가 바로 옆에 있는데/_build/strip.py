import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
# strip.py out.jpg fps w h [crop x,y,w,h] -- files...
out, fps, W, H = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); i = 5; crop = None
if sys.argv[i] != "--": crop = sys.argv[i]; i += 1
fs = sys.argv[i+1:]; rows = []
for f in fs:
    vf = (f"crop={crop.replace(',',':')}," if crop else "") + f"fps={fps},scale={W}:{H}"
    raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    n = len(raw)//(W*H*3); fr = np.frombuffer(raw,np.uint8)[:n*W*H*3].reshape(n,H,W,3); rows.append(fr)
m = max(len(r) for r in rows); im = Image.new("RGB",(m*W,len(rows)*H)); d = ImageDraw.Draw(im)
for y, r in enumerate(rows):
    for x, fr in enumerate(r):
        im.paste(Image.fromarray(fr),(x*W,y*H)); d.text((x*W+2,y*H+2),f"{x/fps:.2f}",fill="red")
im.save(out, quality=90)

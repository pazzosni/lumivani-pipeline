import subprocess,io
from PIL import Image,ImageDraw,ImageFont
ts=[0.4,2.1, 3.3,4.7, 5.8,7.6, 9.4,10.9, 12.0,14.0, 16.6,18.9, 19.5,20.5, 22.0,23.0, 24.5,26.6, 28.2,29.4, 31.0,32.4, 34.9,36.4]
s=Image.new("RGB",(6*360,4*640))
for i,t in enumerate(ts):
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i","final/로아메이플_v1.mp4","-frames:v","1","-f","image2pipe","-c:v","png","-"],capture_output=True).stdout
    im=Image.open(io.BytesIO(p)); 
    if t in(2.1,16.6,26.6,19.5): im.crop((0,480,1080,1500)).save(f"preview/f_{t}.jpg",quality=92)
    im=im.resize((360,640),Image.LANCZOS); ImageDraw.Draw(im).text((8,6),f"{t:.1f}s",(160,160,160),ImageFont.truetype("arial.ttf",22)); s.paste(im,(i%6*360,i//6*640))
s.save("final/로아메이플_v1_장면.jpg",quality=90)
q=Image.new("RGB",(2160,2040)); [q.paste(Image.open(f"preview/f_{t}.jpg"),(i%2*1080,i//2*1020)) for i,t in enumerate((2.1,16.6,26.6,19.5))]; q.save("preview/big.jpg",quality=90)

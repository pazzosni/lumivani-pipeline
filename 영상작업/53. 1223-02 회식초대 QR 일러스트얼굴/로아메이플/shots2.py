import subprocess,io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
ts=[1.2,1.8,10.7,13.2,18.2,18.9,19.4,20.6,21.9,24.0,24.8,25.4,25.9,26.8,30.5,31.4]
def g(t): return Image.open(io.BytesIO(subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i","final/로아메이플_v2.mp4","-frames:v","1","-f","image2pipe","-c:v","png","-"],capture_output=True).stdout)).crop((0,200,1080,1500)).resize((540,650),Image.LANCZOS)
with ThreadPoolExecutor(6) as ex: ims=list(ex.map(g,ts))
s=Image.new("RGB",(4*540,4*650))
for i,(t,im) in enumerate(zip(ts,ims)): ImageDraw.Draw(im).text((8,4),f"{t:.1f}s",(170,170,170),ImageFont.truetype("arial.ttf",24)); s.paste(im,(i%4*540,i//4*650))
s.save("final/로아메이플_v2_장면.jpg",quality=90)

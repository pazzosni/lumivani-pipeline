# 후보 → 그림/ 복사, 맨 아래 얇은 줄 자르기: pick.py 후보이름=고른이름 ...
import sys
from PIL import Image
for a in sys.argv[1:]:
    s,d=a.split("="); im=Image.open(f"후보/{s}.png").convert("RGB"); w,h=im.size
    im.crop((4,0,w-4,h-14)).resize((w,h),Image.LANCZOS).save(f"그림/{d}.png")

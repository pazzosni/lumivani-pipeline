# 영상용 시작·끝 그림: 9:16로 똑같이 잘라 720x1280 (아래 이상한 띠 제거), 8번은 좌우 뒤집어 남편이 루미 쪽을 보게
import sys
from PIL import Image, ImageOps
for n in sys.argv[1:]:
    i=Image.open(n+".png").convert("RGB")
    if n=="k8": i=ImageOps.mirror(i)
    i.crop((10,0,758,1330)).resize((720,1280),Image.LANCZOS).save("v_"+n+".png")

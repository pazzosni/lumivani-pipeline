import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import os
k=int(os.environ.get("K","464")); w=k; H=round(k*832/464); y0=round(H*.13); y1=round(H*.80); h=y1-y0; b=round(k*.11)
C=["1. 버튼을 누르면 틈으로 빛이 새고 열린다","2. 접힌 기계가 땅으로 뻗어 나온다","3. 바퀴가 카메라 앞에서 커진다","4. 카메라가 올라가고 속 기계가 가득 찬다","5. 지붕·뒤쪽·문이 먼저, 문은 들려 있다","6. 전조등 달린 앞모습이 좌우에서 닫힌다","7. 문이 닫히고 보닛은 아직 서 있다","8. 보닛이 마지막에 덮이며 차가 된다"]
S=Image.new("RGB",(w*2+10,(h+b)*4),(255,255,255)); d=ImageDraw.Draw(S); ft=ImageFont.truetype("NG.ttf",round(k*.049))
for i in range(8):
    r=cv2.resize(cv2.imread(f's3_{i+1}.png'),(w,H),interpolation=cv2.INTER_AREA)[y0:y1,:,::-1]; x,y=(i%2)*(w+10),(i//2)*(h+b); S.paste(Image.fromarray(r),(x,y+b)); d.text((x+8,y+round(b*.22)),C[i],font=ft,fill=(20,20,20))
S.save(os.environ.get("OUT","bd.jpg"),quality=90); print(S.size)

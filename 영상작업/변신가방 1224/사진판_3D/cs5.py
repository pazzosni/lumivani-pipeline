import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import os
k=int(os.environ.get("K","464")); w=k; H=round(k*832/464); y0=round(H*.13); y1=round(H*.80); h=y1-y0; b=round(k*.11)
C=["1. 캐리어를 끌고 와서 세운다","2. 바닥에 눕히고 발로 버튼을 누른다","3. 반으로 갈라져 벌떡 서고 속이 펼쳐진다","4. 뼈대가 뻗고 바퀴가 카메라 앞에서 커진다","5. 차 모양의 금속 속몸이 먼저 완성된다","6. 겉판이 뒤에서 앞으로 비늘처럼 덮인다","7. 보닛이 마지막에 닫히고 전조등이 켜진다","8. 완성된 차 옆에 사람이 선다"]
S=Image.new("RGB",(w*2+10,(h+b)*4),(255,255,255)); d=ImageDraw.Draw(S); ft=ImageFont.truetype("NG.ttf",round(k*.049))
for i in range(8):
    r=cv2.resize(cv2.imread(f's3_{i+1}.png'),(w,H),interpolation=cv2.INTER_AREA)[y0-(o:=round(H*.10) if i in(4,7) else 0):y1-o,:,::-1]; x,y=(i%2)*(w+10),(i//2)*(h+b); S.paste(Image.fromarray(r),(x,y+b)); d.text((x+8,y+round(b*.22)),C[i],font=ft,fill=(20,20,20))
S.save(os.environ.get("OUT","bd.jpg"),quality=90); print(S.size)

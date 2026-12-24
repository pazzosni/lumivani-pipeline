# 장면마다 몸 그림 아래쪽이 화면 아래 끝(1920)에 닿는지 재기 + HUD 없는 화면 저장
import build as b, numpy as np
from PIL import Image
import people
print([n for n in dir(people) if 'od' in n or 'PK' in n])
T=[(b.ST[i]+(b.ST[i+1] if i+1<len(b.ST) else b.TOTAL))/2 for i in range(len(b.SC))]; ims=[]
for i in range(len(b.SC)):
    e=(b.ST[i+1] if i+1<len(b.ST) else b.TOTAL)
    for t in (b.ST[i]+.3,e-.1): ims.append(b.scene(i,t).convert('RGB').resize((270,480)))
S=Image.new('RGB',(270*12,960)); [S.paste(m,(270*(k%12),480*(k//12))) for k,m in enumerate(ims)]; S.save('preview/feet.jpg')

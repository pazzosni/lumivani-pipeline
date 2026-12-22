import sys
from PIL import Image
for c in sys.argv[1:]:
    I=[]
    for n in range(1,9):
        try: I.append(Image.open(f'preview/spd_{c}_0{n}.jpg'))
        except FileNotFoundError: break
    g=Image.new('RGB',(I[0].width,sum(i.height+10 for i in I)),'white');y=0
    for i in I: g.paste(i,(0,y)); y+=i.height+10
    g.save(f'preview/cmp_{c}.jpg',quality=86)

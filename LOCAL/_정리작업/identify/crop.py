import csv, sys, os
from PIL import Image, ImageOps
P={p['id']:p for p in csv.DictReader(open(r'H:\LUMIVANI\LOCAL\_정리작업\photos.csv',encoding='utf-8-sig'))}
i, x0, y0, x1, y1, name = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]
im=ImageOps.exif_transpose(Image.open(os.path.join(r'H:\LUMIVANI\LOCAL\사진_원본', P[i]['file'])))
w,h=im.size
im.crop((int(w*x0),int(h*y0),int(w*x1),int(h*y1))).save(os.path.join(r'H:\LUMIVANI\LOCAL\_정리작업\identify', name))
print(w,h)

# -*- coding: utf-8 -*-
"""후보비교.jpg: 장면마다 한 줄, 고른 것은 초록 테두리(맨 왼쪽)"""
from PIL import Image, ImageDraw, ImageFont
P = {"A":["A_03","A_01","A_02"],"B":["B_01","B_02","B_03"],"C":["C_06","C_04","C_05","C_01","C_02","C_03"],"D":["D_07","D_08","D_09","D_02","D_01","D_03"],"E":["E_합침","E_06","E_05","E_04","E_02","E_01"]}
w, h, g = 320, 574, 8; O = Image.new("RGB", (6*(w+g)+g, 5*(h+g)+g), (25,25,25)); d = ImageDraw.Draw(O); f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 26)
for r, (k, L) in enumerate(P.items()):
    for c, n in enumerate(L):
        im = Image.open("후보/%s.png" % n).convert("RGB")
        if k == "E": im = im.crop((160, 560, 760, 1636)) if 0 else im
        x, y = g+c*(w+g), g+r*(h+g); O.paste(im.resize((w, h), 3), (x, y)); d.rectangle((x, y, x+100, y+36), fill=(0,0,0)); d.text((x+6, y+1), n.replace("_합침","_최종"), font=f, fill=(90,255,120) if c == 0 else (255,255,255))
        if c == 0: d.rectangle((x-4, y-4, x+w+3, y+h+3), outline=(60,230,90), width=5)
O.save("후보비교.jpg", quality=88); print(O.size)

import json,os,shutil
from PIL import Image
S=r"H:\LUMIVANI\영상작업\53. 1223-02 회식초대 QR 일러스트얼굴\로아메이플"; o=json.load(open(S+r"\pick.json",encoding="utf-8")); p={"desk":{"top":60}}
for a,b in {"C_clasp":"D_arms","C_show":"D_mic","C_stop":"D_arms","E_mic":"E_phone","E_mic2":"E_phone","A_ball":"A_pop","D_show":"C_arms","D_stop":"C_arms"}.items(): shutil.copy(S+r"\그림\%s.png"%b,"그림/%s.png"%a); p[a]={k:v for k,v in o[b].items() if k in("chin","hh")}
for n,c in dict(bg_studio=(20,40,90),bg_store=(60,50,60),bg_living=(80,55,40),bg_hosp=(120,150,160),bg_er=(40,20,30)).items(): Image.new("RGB",(1088,1920),c).save("그림/%s.png"%n)
d=Image.new("RGBA",(1152,768),(0,0,0,0)); d.paste((14,24,60,255),(0,60,1152,768)); d.save("그림/desk.png"); json.dump(p,open("pick.json","w"))

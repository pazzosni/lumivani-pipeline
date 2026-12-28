# -*- coding: utf-8 -*-
"""사진 배경 위에 렌더(투명 배경, 그림자 포함)를 얹는다. 합침.py 컷 배경그림 렌더폴더 결과폴더 프레임들|all [내림화소] [앞사진폴더]"""
import sys,os,cv2,numpy as np
k,bg,rd,out,fr=sys.argv[1:6]; sh=int(sys.argv[6]) if len(sys.argv)>6 else 0; os.makedirs(out,exist_ok=True)
R=lambda p:cv2.imdecode(np.fromfile(p,np.uint8),-1)
B=cv2.resize(R(bg)[...,:3],(720,1280),interpolation=cv2.INTER_AREA).astype(np.float32)/255
if sh: B=cv2.copyMakeBorder(B,sh,0,0,0,cv2.BORDER_REFLECT_101)[:1280]
lin=lambda x:np.power(x,2.2); gam=lambda x:np.power(x.clip(0,1),1/2.2); rn=np.random.default_rng(1)
fs=sorted(f for f in os.listdir(rd) if f.endswith(".png")) if fr=="all" else ["%03d.png"%int(f) for f in fr.split(",")]
for f in fs:
    x=R(rd+"/"+f).astype(np.float32)/255; a=x[...,3:]; c=x[...,:3]; sd=(c.max(2,keepdims=True)<.02); a=np.where(sd,1-(1-a)**1.35,a)
    y=gam(lin(B)*(1-a)+lin(c)*a); y=y+rn.normal(0,.006,y.shape[:2])[...,None]
    cv2.imencode(".png",(y.clip(0,1)*255+.5).astype(np.uint8))[1].tofile(out+"/"+f)

import numpy as np,cv2,comp12 as c
nm=['-']+open('ps/names.txt').read().split('\n')
def q(f,pts):
    o=c.ps(f)["oid"]; print(f,o.shape,[(p,nm[o[p[1],p[0]]] if o[p[1],p[0]] else '-') for p in pts])
q(410,[(500,740),(640,660),(700,650),(760,680),(800,700),(480,1370),(350,1350),(620,1355),(900,1050)])
q(484,[(400,700),(600,800),(675,880),(850,860),(500,1300),(1000,1000),(900,1300)])
q(465,[(300,770),(500,790)])
s=lambda f:c.rd(f'smoke/{f:04d}.png')
import os
for f in(405,408,410,411,425,440,455,463,466,470,480,485): print(f,s(f)[...,3].max(),(s(f)[...,3]>20).mean().round(4)) if os.path.exists(f'smoke/{f:04d}.png') else print(f,'연기없음')
z=lambda p:cv2.resize(c.rd(p)[...,:3],(432,768))
c.wr('점검_열쇠끝.jpg',np.vstack([np.hstack([z(f'keyok/{f:04d}.png') for f in(410,453,464,474,485)]),np.hstack([z(f'hd11/{f:04d}.png') for f in(410,453,464,474,485)])]))

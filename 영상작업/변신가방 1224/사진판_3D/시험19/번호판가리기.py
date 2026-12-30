# 번호판이 사라진 열쇠(400,410)에서 번호판 자리를 안 쓰게 한다. 원본은 keyok_바퀴가리기전/
import os,shutil,cv2,numpy as np,comp12 as c
for f in(400,410):
    p=f'keyok/{f:04d}.png'; b=f'keyok_바퀴가리기전/{f:04d}.png'
    if not os.path.exists(b): shutil.copy2(p,b)
    r=c.rd(f'key/{f:04d}.png')[...,:3]; m=(r.min(2)>195).astype('u1'); m[:950]=0; m[1500:]=0; m[:,520:]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9)))
    n,l,s,_=cv2.connectedComponentsWithStats(m); i=1+np.argmax(s[1:,4]); print(f,s[i].tolist()); x=c.rd(b); x[...,3][cv2.dilate((l==i).astype('u1'),np.ones((31,31)))>0]=0; c.wr(p,x)

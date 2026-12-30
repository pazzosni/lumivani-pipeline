"""358~485: 새 key / 옛 key 밝기 비율을 번호판 자리(옛 key 최소 채널 95 초과, 비율 0.75 미만)에만 keyok 사진에 곱한다. 투명값은 그대로."""
import cv2,numpy as np
r=lambda p:cv2.imdecode(np.fromfile(p,'u1'),cv2.IMREAD_UNCHANGED)
T=[]
for f in(358,368,379,389,400,410,411,422,432,443,453,464,474,485):
    o=r(f'../시험14/key/{f:04d}.png')[...,:3].astype('f4'); n=r(f'key15/{f:04d}.png')[...,:3].astype('f4'); k=r(f'../시험14/keyok/{f:04d}.png')
    # 번호판만: 비율 .2~.75 인 큰 덩어리(3000점 이상). 옛 key의 바퀴 청록 고리(비율 .05)는 건드리지 않는다. 389는 번호판이 조금 어두워(73~) 기준을 60으로 낮춤
    q=(n.mean(2)+1)/(o.mean(2)+1); m=((o.min(2)>60)&(q<.75)&(q>.2)).astype('u1'); m0=int(((o.min(2)>95)&(q<.75)).sum()); c,lab,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)))); m=np.isin(lab,[i for i in range(1,c) if st[i,4]>3000]).astype('u1')
    if m.any(): v=float(np.median(q[m>0])); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15))); m=np.maximum(m,cv2.dilate(m,np.ones((13,13)))*(k[...,:3].min(2)>80)); m[:,:14]=np.maximum(m[:,:14],m[:,14:30].max(1,keepdims=True)); w=cv2.GaussianBlur(m.astype('f4'),(0,0),1); q=1-w*(1-v)
    else: q=np.ones(m.shape,'f4')
    x=k.copy(); x[...,:3]=np.clip(k[...,:3]*q[...,None],0,255).round(); cv2.imencode('.png',x)[1].tofile(f'keyok/{f:04d}.png')
    cv2.imencode('.png',r(f'key15/{f:04d}.png'))[1].tofile(f'key/{f:04d}.png'); ys,xs=np.where(m>0)
    print(f,m0,int(m.sum()),(xs.min(),xs.max(),ys.min(),ys.max()) if len(xs) else '','비율 %.2f'%q[m>0].mean() if len(xs) else '','번호판 밖 달라짐 %.2f%%'%((np.abs(n-o).max(2)>10)&(m==0)).mean().__mul__(100))
    s=lambda a:cv2.resize(a[...,:3].astype('u1'),(230,409),interpolation=cv2.INTER_AREA); t=np.vstack([s(k),s(x)]); cv2.putText(t,str(f),(5,22),0,.7,(0,0,255),2); T.append(t)
cv2.imencode('.jpg',np.vstack([np.hstack(T[:7]),np.hstack(T[7:])]))[1].tofile('점검_번호판15.jpg')

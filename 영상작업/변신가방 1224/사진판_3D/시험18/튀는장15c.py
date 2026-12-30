"""v15에만 새로 생긴 튐: (v15 - v14) 차이가 한두 장만 커졌다 돌아오는 네모. 카메라·부품 움직임은 두 판이 같아 저절로 빠진다. 합성 안에서 바탕과 다른 튐도 따로"""
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
CUT=[309,358,411,486,503,521]; r=lambda p:cv2.resize(cv2.imdecode(np.fromfile(p,'u1'),1),(34,60),interpolation=cv2.INTER_AREA).astype('f4')
def one(f): return f,r(f'hd12g/{f:04d}.png')-r(f'../시험14/hd12g/{f:04d}.png')
with ThreadPoolExecutor(8) as ex: X=dict(ex.map(one,range(252,605)))
R=[]
for w in(1,2):
    for f in range(253,605-w):
        if any(q in CUT for q in range(f,f+w+1)): continue
        a,b,b2,z=X[f-1],X[f],X[f+w-1],X[f+w]; d=(np.minimum(np.abs(b-a),np.abs(b2-z))*(np.sign(b-a)==np.sign(b2-z))).max(2); m=(d>7)&(np.abs(a-z).max(2)<d*.6)
        if m.any(): y,x=np.unravel_index((d*m).argmax(),d.shape); R.append((round(float((d*m).max()),1),int(m.sum()),f,w,int(x*32),int(y*32)))
R.sort(reverse=True); print('v15에만 생긴 튐',len(R)); [print(*q) for q in R[:40]]

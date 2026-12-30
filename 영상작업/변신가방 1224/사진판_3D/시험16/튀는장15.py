"""python 튀는장15.py [hd12g] : 32x32 네모마다 밝기·색이 앞뒤 장과 다르고 앞뒤끼리는 비슷한(튀었다 돌아온) 장을 33~604 전 구간에서 찾는다. 컷 경계는 건너뛴다"""
import cv2,numpy as np,sys
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1] if len(sys.argv)>1 else 'hd12g'; CUT={33,74,124,202,252,309,358,411,486,503,521}
def rd(f): a=cv2.imdecode(np.fromfile(f'{D}/{f:04d}.png','u1'),1); return cv2.resize(a,(34,60),interpolation=cv2.INTER_AREA).astype('f4')
with ThreadPoolExecutor(6) as ex: X=dict(zip(range(33,605),ex.map(rd,range(33,605))))
R=[]
for w in(1,2):                      # 한 장 튐, 두 장 튐
    for f in range(34,604-w+1):
        if any(c in CUT for c in range(f,f+w+1)): continue
        a,b,z=X[f-1],X[f],X[f+w]; b2=X[f+w-1]; e=np.abs(a-z).max(2); q=np.minimum(np.abs(b-a),np.abs(b2-z)); s=np.sign(b-a)==np.sign(b2-z); d=(q*s).max(2); m=(d>7)&(e<d*.6)
        if m.any(): y,x=np.unravel_index((d*m).argmax(),d.shape); R.append((round(float((d*m).max()),1),int(m.sum()),f,w,int(x*32),int(y*32)))
R.sort(reverse=True); print('튐 크기, 네모 수, 장, 길이, x, y'); [print(*r) for r in R[:40]]; print('모두',len(R))

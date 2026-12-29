"""한 장만 튀는 곳 찾기: 앞뒤 장의 평균과 크게 다른데 앞뒤끼리는 비슷한 자리. 결과는 로그와 점검_튐.jpg"""
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
CUT={33,74,124,202,252,309,358,411,486,503,521}
rd=lambda f:cv2.GaussianBlur(cv2.resize(cv2.imdecode(np.fromfile(f'hd12/{f:04d}.png','u1'),1),(270,480),interpolation=cv2.INTER_AREA),(0,0),1.5).astype('f4')
with ThreadPoolExecutor(12) as ex: X=dict(zip(range(33,605),ex.map(rd,range(33,605))))
R=[]; J=[]
for f in range(34,604):
    if f in CUT or f+1 in CUT: continue
    a,b,c=X[f-1],X[f],X[f+1]; d=np.minimum(np.abs(b-a),np.abs(b-c)).max(2); s=np.sign(b-a)==np.sign(b-c); e=np.abs(a-c).max(2); m=(d>22)&s.any(2)&(e<d*.5); n,l,st,_=cv2.connectedComponentsWithStats(m.astype('u1'))
    if n>1: i=1+st[1:,4].argmax(); R.append((int(st[i,4]),f,[int(v)*4 for v in st[i,:4]]))
    J.append((round(float(np.abs(b-a).mean()),1),f))
R.sort(reverse=True); print('한 장 튐(넓이 순)',[r for r in R if r[0]>=15][:30]); print('앞 장과 차이 큰 순',sorted(J,reverse=True)[:15])
if R:
    T=[]
    for n,f,(x,y,w,h) in R[:8]:
        cx,cy=x+w//2,y+h//2; x0,y0=int(np.clip(cx-180,0,720)),int(np.clip(cy-180,0,1560)); t=np.hstack([cv2.imdecode(np.fromfile(f'hd12/{g:04d}.png','u1'),1)[y0:y0+360,x0:x0+360] for g in(f-1,f,f+1)]); cv2.putText(t,str(f),(5,30),0,1,(0,0,255),2); T.append(t)
    T+=[T[0]*0]*(len(T)%2); cv2.imencode('.jpg',np.vstack([np.hstack(T[i:i+2]) for i in range(0,len(T),2)]))[1].tofile('점검_튐.jpg')

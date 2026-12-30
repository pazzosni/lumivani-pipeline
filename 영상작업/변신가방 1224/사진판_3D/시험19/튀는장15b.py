"""움직이는 부품이 지나간 자리는 빼고 진짜로 튄 네모만. 조건: 앞뒤 장과 7 이상 다르고 앞뒤끼리는 비슷, 그 네모의 부품 번호가 세 장 모두 거의 같고(95%) 둘레도 같음.
바탕(hd11)에서도 같이 튀면 '바탕'(물보라·김·빛 등 3D에 있는 것), 아니면 '합성'"""
import cv2,numpy as np,comp12 as c
from concurrent.futures import ProcessPoolExecutor
CUT=[33,74,124,202,252,309,358,411,486,503,521,605]
def one(f):
    s=lambda d:cv2.resize(c.rd(f'{d}/{f:04d}.png')[...,:3],(34,60),interpolation=cv2.INTER_AREA).astype('f4')
    a=c.ps(f); o=cv2.resize(a['oid'].astype('f4'),(270,480),interpolation=cv2.INTER_NEAREST).astype('i4')
    sm=np.zeros((60,34),'f4')
    try: sm=cv2.resize(c.rd(f'smoke/{f:04d}.png')[...,3],(34,60),interpolation=cv2.INTER_AREA).astype('f4')
    except Exception: pass
    return f,s('hd12g'),s('hd11'),o,sm
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex: X={r[0]:r[1:] for r in ex.map(one,range(33,605),chunksize=8)}
    R=[]
    for w in(1,2):
        for f in range(34,604-w+1):
            if any(q in CUT for q in range(f,f+w+1)): continue
            def sp(i): a,b,b2,z=X[f-1][i],X[f][i],X[f+w-1][i],X[f+w][i]; return (np.minimum(np.abs(b-a),np.abs(b2-z))*(np.sign(b-a)==np.sign(b2-z))).max(2),np.abs(a-z).max(2)
            d,e=sp(0); db,_=sp(1); O=[X[k][2] for k in range(f-1,f+w+1)]; ch=np.max([(o!=O[0]).astype('f4') for o in O],0); ch=cv2.resize(ch,(34,60),interpolation=cv2.INTER_AREA); ch=cv2.dilate(ch,np.ones((3,3)))
            sm=np.max([X[k][3] for k in range(f-1,f+w+1)],0); m=(d>7)&(e<d*.6)&(ch<.05)
            if m.any():
                y,x=np.unravel_index((d*m).argmax(),d.shape); R.append((round(float(d[y,x]),1),int(m.sum()),f,w,int(x*32),int(y*32),'바탕' if db[y,x]>d[y,x]*.5 else '합성','김' if sm[y,x]>3 else '', '길·배경' if X[f][2][y*8+4,x*8+4]==0 else '부품'))
    R.sort(reverse=True); print('모두',len(R)); [print(*r) for r in [q for q in R if q[6]=="합성" or q[8]=="부품"][:60]]
    import collections; print(sorted(collections.Counter(r[2]//10*10 for r in R).items()))

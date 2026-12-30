"""깜박임15c.py와 같은 계산(만든 그림/hd12 밝기 비율, 32x32 칸, 앞뒤 장 둘 다와 같은 쪽으로 어긋난 칸). python 깜박임16.py hd12폴더 검사할폴더 이름"""
import cv2,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
CUT=(33,74,124,202,252,309,358,411,486,503,521,605); FS=list(range(33,605)); W=np.array([.114,.587,.299],'f4')
def g(p): a=cv2.imdecode(np.fromfile(p,'u1'),1).astype('f4')@W; return cv2.resize(a,(32,32),interpolation=cv2.INTER_AREA)
def j(q): cv2.setNumThreads(1); return g(f'{q[0]}/{q[2]:04d}.png'),g(f'{q[1]}/{q[2]:04d}.png')
if __name__=='__main__':
    a_,b_,nm=sys.argv[1:4]
    with ProcessPoolExecutor(6) as p: R=list(p.map(j,[(a_,b_,f) for f in FS],chunksize=16))
    A=np.array([r[0] for r in R]); B=np.array([r[1] for r in R]); r=(B+2)/(A+2); print('##',nm,':',b_,'/',a_)
    print('비율 전체 평균 %.4f 최소 %.3f 최대 %.3f'%(r.mean(),r.min(),r.max())); out=[]
    for i in range(1,len(FS)-1):
        f=FS[i]
        if f in CUT or f+1 in CUT: continue
        a,b=r[i]-r[i-1],r[i]-r[i+1]; s=np.where(a*b>0,np.sign(a)*np.minimum(abs(a),abs(b)),0); lv=abs(s)*A[i]
        for y,x in zip(*np.nonzero((abs(s)>.03)&(lv>1))): out.append((lv[y,x],f,y,x,s[y,x],A[i][y,x]))
    out.sort(reverse=True); fs={}
    for o in out: fs.setdefault(o[1],[]).append(o)
    print('튀는 칸',len(out),'장 수',len(fs),'/ 밝기차 5 넘는 칸',sum(o[0]>5 for o in out),'/ 10 넘는 칸',sum(o[0]>10 for o in out))
    print('컷별 칸 수:',' '.join('%d~%d:%d'%(c,d-1,sum(c<=o[1]<d for o in out)) for c,d in zip(CUT,CUT[1:])))
    for o in out[:25]: print('%d장 칸(행%d,열%d) 비율차 %+.3f 밝기 %.0f 밝기차 %.1f'%(o[1],o[2],o[3],o[4],o[5],o[0]))
    print('장별 칸 수:',' '.join(f'{f}:{len(v)}' for f,v in sorted(fs.items())))
    d=abs(np.diff(r,axis=0)).mean((1,2)); m=[(d[i-1],FS[i]) for i in range(1,len(FS)) if FS[i] not in CUT]; print('장 전체 비율 변화 큰 곳:',[(f,round(float(v),4)) for v,f in sorted(m,reverse=True)[:12]]); print()

"""장마다 hd12a/hd12 밝기 비율을 32x32 칸으로 구해, 앞뒤 장 둘 다와 같은 쪽으로 어긋난(한 장만 튀는) 칸을 찾는다"""
import cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
CUT=(33,74,124,202,252,309,358,411,486,503,521,605); FS=list(range(33,605)); W=np.array([.114,.587,.299],'f4')
def g(p): a=cv2.imdecode(np.fromfile(p,'u1'),1).astype('f4')@W; return cv2.resize(a,(32,32),interpolation=cv2.INTER_AREA)
def j(f): cv2.setNumThreads(1); return g(f'hd12/{f:04d}.png'),g(f'hd12a/{f:04d}.png')
if __name__=='__main__':
    with ProcessPoolExecutor(6) as p: R=list(p.map(j,FS,chunksize=16))
    A=np.array([r[0] for r in R]); B=np.array([r[1] for r in R]); r=(B+2)/(A+2); np.savez('깜박임15b.npz',A=A,B=B,r=r)
    print('비율 전체 평균 %.4f 최소 %.3f 최대 %.3f'%(r.mean(),r.min(),r.max())); out=[]
    for i in range(1,len(FS)-1):
        f=FS[i]
        if f in CUT or f+1 in CUT: continue
        a,b=r[i]-r[i-1],r[i]-r[i+1]; s=np.where(a*b>0,np.sign(a)*np.minimum(abs(a),abs(b)),0); lv=abs(s)*A[i]   # lv: 밝기 값(0~255)으로 튄 크기
        for y,x in zip(*np.nonzero((abs(s)>.03)&(lv>1))): out.append((lv[y,x],f,y,x,s[y,x],A[i][y,x]))
    out.sort(reverse=True); fs={}
    for o in out: fs.setdefault(o[1],[]).append(o)
    print('튀는 칸',len(out),'장 수',len(fs))
    for o in out[:25]: print('%d장 칸(행%d,열%d) 비율차 %+.3f 밝기 %.0f 밝기차 %.1f'%(o[1],o[2],o[3],o[4],o[5],o[0]))
    print('장별 칸 수:',' '.join(f'{f}:{len(v)}' for f,v in sorted(fs.items())))
    d=abs(np.diff(r,axis=0)).mean((1,2)); m=[(d[i-1],FS[i]) for i in range(1,len(FS)) if FS[i] not in CUT]; print('장 전체 비율 변화 큰 곳:',[(f,round(float(v),4)) for v,f in sorted(m,reverse=True)[:12]])

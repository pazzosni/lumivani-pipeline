"""python 후보15.py 결과.jpg 칸폭 장 : 렌더 | 옛 고른 것 | 새 후보 4"""
import sys,cv2,numpy as np,glob
r=lambda p:cv2.imdecode(np.fromfile(p,'u1'),-1)[...,:3]; w=int(sys.argv[2]); R=[]
for f in map(int,sys.argv[3:]):
    P=[('key',f'key/{f:04d}.png'),('old',f'../시험14/keyok/{f:04d}.png')]+[(p[-6:-4],p) for p in sorted(glob.glob(f'그림12/k{f:03d}_*.png'))]; t=[]
    for n,p in P: a=cv2.resize(r(p),(w,w*16//9),interpolation=cv2.INTER_AREA)[int(w*.3):int(w*1.62)]; cv2.putText(a,f'{f} {n}',(5,22),0,.65,(0,0,255),2); t.append(a)
    t+=[t[0]*0]*(6-len(t)); R.append(np.hstack(t))
cv2.imencode('.jpg',np.vstack(R),[1,92])[1].tofile(sys.argv[1])

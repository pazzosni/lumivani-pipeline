# 원본 + 후보 3장씩 크게. python 후보표.py 결과.jpg 칸수 번호...
import sys,cv2,numpy as np,glob
q=lambda p:cv2.resize(cv2.imdecode(np.fromfile(p,'u1'),1),(200,356),interpolation=cv2.INTER_AREA); R=[]
for f in map(int,sys.argv[3:]):
    c=sorted(glob.glob(f'그림12/k{f:03d}_*.png')); t=[q(f'key/{f:04d}.png')]+[q(p) for p in c[-4:]]
    for x,s in zip(t,[str(f)]+[p[-6:-4] for p in c[-4:]]): cv2.putText(x,s,(5,24),0,.8,(0,0,255),2)
    R.append(np.hstack(t+[t[0][:,:6]*0]))
n=int(sys.argv[2]); R+=[R[0]*0]*(-len(R)%n); cv2.imencode('.jpg',np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,88])[1].tofile(sys.argv[1])

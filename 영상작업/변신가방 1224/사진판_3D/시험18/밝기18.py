"""장마다 구역별 평균 밝기와 앞 장과의 차이: python 밝기18.py 폴더 시작 끝"""
import cv2,numpy as np,sys
d,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); P=None; Q=None
for f in range(a,b):
    x=cv2.resize(cv2.imdecode(np.fromfile(f'{d}/{f:04d}.png','u1'),0),(108,192),interpolation=cv2.INTER_AREA).astype('f4'); r=x[:192].reshape(6,32,3,36).mean((1,3)); s=[x[:64].mean(),x[64:128].mean(),x[128:].mean(),x[128:,36:72].mean()]
    if P is not None: D=r-P; k=np.unravel_index(np.abs(D).argmax(),D.shape); print(f,'위/중/아래/아래가운데',*['%.1f'%v for v in s],'| 최대 구역 변화 %+.1f @행%d열%d | 장 차이 %.1f'%(D[k],*k,np.abs(x-Q).mean()))
    P,Q=r,x

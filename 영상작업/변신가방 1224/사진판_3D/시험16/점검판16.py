"""hd16bg의 33~604장을 6장 간격, 360폭으로 한 장에 24칸(6x4)씩 → 점검16_1.jpg …"""
import cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
F=list(range(33,605,6))
def r(f):
    a=cv2.imdecode(np.fromfile(f'hd16bg/{f:04d}.png','u1'),1); a=cv2.resize(a,(360,640),interpolation=cv2.INTER_AREA); cv2.putText(a,f'{f:04d}',(6,24),0,.7,(0,0,255),2,cv2.LINE_AA); return a
if __name__=='__main__':
    with ProcessPoolExecutor(6) as p: T=list(p.map(r,F))
    for i in range(0,len(T),24):
        t=T[i:i+24]; t+=[np.zeros_like(T[0])]*(24-len(t)); cv2.imencode('.jpg',np.vstack([np.hstack(t[j:j+6]) for j in range(0,24,6)]),[1,92])[1].tofile(f'점검16_{i//24+1}.jpg')
    print(len(T),'칸')

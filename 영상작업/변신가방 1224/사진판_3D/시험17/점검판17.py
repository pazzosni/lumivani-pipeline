"""hd17g의 FR(78~90, 117~292)을 2장 간격, 270폭으로 한 장에 32칸(8x4)씩 → 점검17_1.jpg …"""
import cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
F=(list(range(78,91))+list(range(117,293)))[::2]
def r(f):
    a=cv2.imdecode(np.fromfile(f'hd17g/{f:04d}.png','u1'),1); a=cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA); cv2.putText(a,f'{f:04d}',(6,22),0,.65,(0,0,255),2,cv2.LINE_AA); return a
if __name__=='__main__':
    with ProcessPoolExecutor(6) as p: T=list(p.map(r,F))
    for i in range(0,len(T),32):
        t=T[i:i+32]; t+=[np.zeros_like(T[0])]*(32-len(t)); cv2.imencode('.jpg',np.vstack([np.hstack(t[j:j+8]) for j in range(0,32,8)]),[1,92])[1].tofile(f'점검17_{i//32+1}.jpg')
    print(len(T),'칸')

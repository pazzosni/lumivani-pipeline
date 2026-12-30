"""BG_e2_원본.png 의 왼쪽 가장자리(뒤집어 이으면 세로 띠)와 x=801 옅은 줄의 밝기만 편다 -> BG_e2.png"""
import cv2,numpy as np
q=lambda p:cv2.imdecode(np.fromfile(p,'u1'),1)
a=q('BG_e2_원본.png').astype('f4'); h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w].astype('f4')
g=1+.10*np.exp(-x/45)*np.clip((1250-y)/150,0,1)+.045*np.exp(-((x-801)/22)**2)*np.clip((850-y)/30,0,1)
b=np.clip(a*g[...,None]+np.random.default_rng(1).uniform(-.5,.5,a.shape),0,255).round().astype('u1'); cv2.imencode('.png',b)[1].tofile('BG_e2.png')
m=lambda z:np.hstack([z[:1300,::-1],z[:1300]]); o=np.vstack([m(a.astype('u1')),m(b)]); cv2.imencode('.jpg',cv2.resize(o,(900,1260),interpolation=cv2.INTER_AREA))[1].tofile('점검_하늘띠.jpg')

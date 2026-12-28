# -*- coding: utf-8 -*-
"""걷는 동안 가방 옆면이 하늘빛으로 밝아지는 것을 어두운 티타늄 색으로 눌러 준다. python 가방색.py 입력.mp4 출력.mp4 x0 y0 x1 y1 [밝기]  (상자 안의 푸르고 밝은 곳만)"""
import sys,subprocess,numpy as np
from scipy.ndimage import gaussian_filter as gf, binary_closing as bc, binary_opening as bo
i,o=sys.argv[1:3]; x0,y0,x1,y1=map(int,sys.argv[3:7]); T=float(sys.argv[7]) if len(sys.argv)>7 else 62; W,H=720,1280
a=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",i,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout,"uint8").reshape(-1,H,W,3).copy()
w=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","720x1280","-r","16","-i","-","-c:v","libx264","-crf","10","-pix_fmt","yuv420p",o],stdin=subprocess.PIPE)
for f in a:
    r=f[y0:y1,x0:x1].astype(float); L=r.mean(-1); m=(r[...,2]>r[...,0]+4)&(L>T); m=bc(bo(m,iterations=1),iterations=4)&(r[...,0]<r[...,2]+14); k=gf(m.astype(float),1.6)
    N=T+(L-T)*.22; n=.35*r*(N/np.maximum(L,1))[...,None]+.65*N[...,None]*np.array([.99,1,1.02]); k=k[...,None]; f[y0:y1,x0:x1]=(r*(1-k)+n*k).clip(0,255).astype("uint8"); w.stdin.write(f.tobytes())
w.stdin.close(); w.wait()

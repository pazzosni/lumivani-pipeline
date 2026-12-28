# -*- coding: utf-8 -*-
"""Qwen Edit 결과를 원본에 화소 단위로 맞춘다(받침 자리는 빼고 계산). python align.py 원본 결과.png 편집본..."""
import sys, cv2, numpy as np
o=cv2.imdecode(np.fromfile(sys.argv[1],np.uint8),1); h,w=o.shape[:2]
m=np.full((h,w),255,np.uint8); m[740:1170]=0; m[:20]=0; m[-60:]=0
g=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(0,0),1.5)
for k,f in enumerate(sys.argv[3:]):
    e=cv2.imdecode(np.fromfile(f,np.uint8),1); W=np.eye(2,3,dtype=np.float32)
    cc,W=cv2.findTransformECC(g(o),g(e),W,cv2.MOTION_AFFINE,(3,300,1e-7),m,5)
    a=cv2.warpAffine(e,W,(w,h),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    s=m>0; gain=[np.polyfit(a[...,c][s].astype(float),o[...,c][s].astype(float),1) for c in range(3)]
    a=np.clip(np.dstack([a[...,c]*gain[c][0]+gain[c][1] for c in range(3)]),0,255).astype(np.uint8)
    print(f[-8:],round(cc,4),W.round(3).tolist(),"오차",np.abs(a.astype(int)-o)[s].mean().round(2))
    cv2.imencode(".png",a)[1].tofile(sys.argv[2].replace(".png","_%d.png"%(k+1)))

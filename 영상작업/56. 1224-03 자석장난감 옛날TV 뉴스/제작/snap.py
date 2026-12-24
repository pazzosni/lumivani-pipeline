import sys,numpy as np
from core import *
for n in sys.argv[1:]:
    F=[np.asarray(f if not isinstance(f,bytes) else Image.frombytes("RGB",(w,h),f),np.int16)[::4,::4] for f in frames_(n)]
    print(n,len(F),[round(float(np.abs(F[i+1]-F[i]).mean()),1) for i in range(len(F)-1)])

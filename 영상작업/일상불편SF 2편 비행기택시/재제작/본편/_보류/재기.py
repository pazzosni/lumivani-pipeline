import cv2,numpy as np,sys
from scipy.ndimage import gaussian_filter1d as g1
D=cv2.DISOpticalFlow_create(2)
def load(v):
    c=cv2.VideoCapture(v);G=[]
    while 1:
        o,f=c.read()
        if not o: return G
        G.append(cv2.resize(cv2.cvtColor(f,6),(360,640),interpolation=3))
for v in sys.argv[1:]:
    G=load(v); M=[np.linalg.norm(D.calc(a,b,None),axis=2)[::4,::4] for a,b in zip(G,G[1:])]; V=np.array([np.sort(m.ravel())[-m.size//6:].mean() for m in M]); s=g1(V,3); q=s>.3
    print(v[-24:],"%.3f"%np.mean(np.abs(V-s)[q]/s[q])); print(" ".join("%.1f"%x for x in V))
    M=np.array(M); T=np.array([m>=np.sort(m.ravel())[-m.size//6] for m in M]).mean(0); 
    for r in range(8): print("".join("%3d"%(100*T[r*20:r*20+20, k*10:k*10+10].mean()) for k in range(9)))

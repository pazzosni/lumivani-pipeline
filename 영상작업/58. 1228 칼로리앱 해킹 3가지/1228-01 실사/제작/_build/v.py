import sys; sys.path.insert(0, r"H:\LUMIVANI\tools\떨림방지"); from 떨림검사 import *
for f in sys.argv[1:]:
    G=load(f); D=cv2.DISOpticalFlow_create(2); v=[]
    for a,b in zip(G,G[1:]): m=np.linalg.norm(D.calc(a,b,None),axis=2)[::4,::4].ravel(); v.append(np.sort(m)[-len(m)//6:].mean())
    v=np.array(v); s=g1(v,3); r=v/s; print(f[-10:], [round(float(r[k::4].mean()),2) for k in range(4)], " ".join("%.1f"%x for x in v))

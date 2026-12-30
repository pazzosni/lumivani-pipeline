import comp12 as c,grade13 as g,numpy as np,cv2,os
T=[]
for f in(322,345,392):
    ct=c.Cut(c.cutof(f)); p=f'smoke/{f:04d}.png'; o=c.comp(f,c.rd(f'시험a/{f:04d}.png')[...,:3],ct,c.rd(p) if os.path.exists(p) else None); o=g.grade(o,f); c.wr(f'시험a/합_{f:04d}.png',o); T.append(cv2.resize(o,(600,1067),interpolation=cv2.INTER_AREA))
c.wr('점검_시험합.jpg',np.hstack(T))

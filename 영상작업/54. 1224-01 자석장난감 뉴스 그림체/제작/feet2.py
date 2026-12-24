import sys, numpy as np, build as b, people
o=people.blit; low={}; cur=[0]
def bl(fr,key,img,M,*a,**k):
    if isinstance(key,tuple) and key[0] in people.PK:
        w,h=img.size; al=np.asarray(img)[-1,:,3]; x=np.where(al>128)[0]
        if len(x): y=min((M@np.array([q,h,1.]))[1] for q in (x[0],x[-1])); low.setdefault(cur[0],[]).append((y,key[0]))
    return o(fr,key,img,M,*a,**k)
people.blit=bl
for i in range(0,int(b.TOTAL*30),6):
    t=i/30; k=max(j for j in range(len(b.SC)) if b.ST[j]<=t+1e-6); cur[0]=k; b.scene(k,t)
for k,v in low.items(): print(k,min(v),'OK' if min(v)[0]>=1920 else '모자람')

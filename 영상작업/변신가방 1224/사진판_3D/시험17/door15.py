import ao13 as A,numpy as np,cv2,sys
from concurrent.futures import ProcessPoolExecutor
def j(f):
    Z,O,E,L=A.rd(f); m=A.DOOR[np.clip(O,0,len(A.NM)-1)]&(Z<1e9); return f,int(m.sum()),m.mean()*100
if __name__=='__main__':
    print('DOOR names',int(A.DOOR.sum()))
    with ProcessPoolExecutor(4) as p:
        for f,n,q in p.map(j,range(33,605)):
            if n: print(f,n,'%.2f%%'%q)

import cv2,numpy as np,sys
R=[]
for n in sys.argv[2:]:
    c=cv2.VideoCapture('영상14/'+n+'.mp4'); F=[]
    while 1:
        o,f=c.read()
        if not o: break
        F.append(f)
    print(n,len(F),F[0].shape,c.get(5)); R.append(np.hstack([cv2.resize(F[int(i)],(270,480),interpolation=cv2.INTER_AREA) for i in np.linspace(0,len(F)-1,7)]))
cv2.imencode('.jpg',np.vstack(R))[1].tofile(sys.argv[1])

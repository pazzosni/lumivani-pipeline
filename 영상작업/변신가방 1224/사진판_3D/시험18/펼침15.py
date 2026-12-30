"""python 펼침15.py 영상 : 6장 간격 펼침 그림"""
import sys,cv2,numpy as np,os,shutil,tempfile
for p in sys.argv[1:]:
    t=os.path.join(tempfile.gettempdir(),'w15.mp4'); shutil.copy2(p,t); v=cv2.VideoCapture(t); F=[]
    while True:
        k,a=v.read()
        if not k: break
        F.append(a)
    v.release(); T=[]
    for i in range(0,len(F),6): a=cv2.resize(F[i],(340,604),interpolation=cv2.INTER_AREA); cv2.putText(a,str(i),(5,26),0,.9,(0,0,255),2); T.append(a)
    T+=[T[0]*0]*(-len(T)%7); o=p[:-4]+'_펼침.jpg'; cv2.imencode('.jpg',np.vstack([np.hstack(T[i:i+7]) for i in range(0,len(T),7)]),[1,90])[1].tofile(o); print(o,len(F))

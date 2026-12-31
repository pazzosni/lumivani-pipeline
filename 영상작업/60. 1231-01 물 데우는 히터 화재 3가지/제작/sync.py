import os,sys,json,numpy as np,cv2,soundfile as sf
T=json.load(open("timeline.json",encoding="utf-8")); full=np.zeros(int(40*24000))
for l in T["lines"]: a,r=sf.read("_build/l%d.wav"%l["i"]); i=int(l["start"]*24000); full[i:i+len(a)]+=a
C=json.load(open("cuts.json"))["anchor"]
for n,t0 in ((k,v[0]) for k,v in C.items()):
    if n not in sys.argv[1:]: continue
    c=cv2.VideoCapture(f"_build/k_{n}.mp4"); F=[]
    while 1:
        ok,f=c.read()
        if not ok: break
        F.append(f)
    G=[f[330:560,220:480] for f in F]; det=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml"); op=[]; M=[]
    for f in F:
        b=det.detectMultiScale(cv2.cvtColor(f,6),1.1,5,minSize=(150,150))
        if len(b): x,y,w,h=max(b,key=lambda q:q[2]); last=(x,y,w,h)
        x,y,w,h=last; m=f[y+int(h*.68):y+int(h*.98),x+int(w*.27):x+int(w*.73)]; m=cv2.resize(m,(120,80)); M.append(m); g=cv2.cvtColor(m,6).astype(float); op.append((g<np.median(g)*.55).mean()+ .5*((g>np.median(g)*1.35)).mean())
    op=np.array(op); e=np.array([np.sqrt((full[int((t0+i/30-.017)*24000):int((t0+i/30+.017)*24000)]**2).mean()) for i in range(len(F))]); e=np.nan_to_num(e); e=np.convolve(e,[.25,.5,.25],"same"); z=lambda v:(v-v.mean())/(v.std()+1e-9)
    R=[(k,round(float((z(op)[max(0,k):len(op)+min(0,k)]*z(e)[max(0,-k):len(e)-max(0,k)]).mean()),2)) for k in range(-7,8)]; print(n,"입이 늦으면 +:",R)
    cc=14; o=np.zeros((-(-len(M)//cc)*98,cc*120,3),np.uint8)
    for i,m in enumerate(M): yy,xx=i//cc*98,i%cc*120; o[yy:yy+80,xx:xx+120]=m; o[yy+82:yy+94,xx:xx+int(118*min(1,e[i]/e.max()))]=(0,220,255); cv2.putText(o,"%.2f"%(t0+i/30),(xx+2,yy+12),0,.36,(0,255,0),1)
    cv2.imwrite(f"_build/sync_{n}.png",o)

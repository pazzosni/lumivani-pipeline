"""python dust.py 프레임폴더 결과.mp4 폭 : 먼지, 파편, 불꽃, 색을 얹는다"""
import cv2,numpy as np,json,sys,subprocess
D,OUT,OW=sys.argv[1],sys.argv[2],int(sys.argv[3]); OH=OW*16//9; C=json.load(open("cams.json")); g=np.random.default_rng(4); CUT=[0,1.55,2.95,5.18]; SL=4.95
def tex(s):
    n=sum(cv2.resize(g.normal(0,1,(k,k)).astype(np.float32),(128,128),interpolation=cv2.INTER_CUBIC)*w for k,w in((4,1),(8,.6),(16,.35),(32,.18))); y,x=np.mgrid[-1:1:128j,-1:1:128j]; r=np.sqrt(x*x+y*y); a=np.clip(1-r,0,1)**1.3*np.clip(.62+.38*n,0,1.3); return np.clip(a,0,1).astype(np.float32)
TX=[tex(i) for i in range(8)]; P=[]
def burst(t0,c,n,sp,up,sz,life,op,ring=False):
    for _ in range(n): a=g.uniform(0,6.283); v=sp*g.uniform(.35,1); P.append(dict(k="d",t=t0+g.uniform(0,.08),p=np.array(c)+[g.normal(0,.15),g.normal(0,.15),.05],v=np.array([np.cos(a)*v,np.sin(a)*v,up*g.uniform(.2,1)]),s=sz*g.uniform(.6,1.4),l=life*g.uniform(.6,1.2),o=op,x=int(g.integers(8)),r=g.uniform(0,360)))
def chips(t0,c,n,sp,kind):
    for _ in range(n): a=g.uniform(0,6.283); v=sp*g.uniform(.3,1); P.append(dict(k=kind,t=t0+g.uniform(0,.06),p=np.array(c)+g.normal(0,.12,3)+[0,0,.05],v=np.array([np.cos(a)*v,np.sin(a)*v,sp*g.uniform(.4,1.2)]),s=g.uniform(.004,.016),l=g.uniform(.5,1.1) if kind=="c" else g.uniform(.15,.4)))
burst(.82,(.1,-.1,0),16,1.6,.5,.22,.8,.30); burst(1.35,(.1,-.1,0),14,2.0,.7,.35,.9,.28); chips(1.0,(.1,-.1,.3),40,2.2,"s"); chips(1.4,(0,0,.5),30,2.6,"s")
for y in(-.9,.9): burst(2.42,(-.9,y,0),16,2.0,.6,.45,1.2,.32); chips(2.42,(-.9,y,0),16,2.2,"c")
for y in(-1.0,1.0): burst(SL-.03,(1.35,y,0),34,4.6,1.5,.65,1.15,.30); chips(SL-.03,(1.35,y,0),70,4.6,"c"); chips(SL,(1.35,y,.3),45,4,"s")
burst(SL+.02,(.6,0,0),18,5.0,.8,.7,1.0,.22)
for i in range(16): t=2.9+i*.11; chips(t,(g.uniform(-1.2,-.2),g.uniform(-.8,.8),g.uniform(.8,3.0)),5,1.8,"s")
for i in range(9): t=5.35+i*.13; chips(t,(2.1-i*.38,.75,.65),6,1.6,"s")
def proj(m,l,p):
    m=np.array(m); q=m[:3,:3].T@(np.asarray(p)-m[:3,3]); z=-q[2]
    if z<.15: return None
    k=l/24*OH/z; return OW/2+q[0]*k,OH/2-q[1]*k,k,z
def add(im,x,y,r,tx,rot,o,c):
    r=int(max(2,r)); 
    if r>OW*1.6: return
    T=cv2.warpAffine(cv2.resize(tx,(2*r,2*r)),cv2.getRotationMatrix2D((r,r),rot,1),(2*r,2*r))*o; x0,y0=int(x)-r,int(y)-r; a,b,c_,d=max(0,x0),max(0,y0),min(OW,x0+2*r),min(OH,y0+2*r)
    if a>=c_ or b>=d: return
    A=T[b-y0:d-y0,a-x0:c_-x0,None]; im[b:d,a:c_]=im[b:d,a:c_]*(1-A)+np.array(c,np.float32)*A
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{OW}x{OH}","-r","30","-i","-","-c:v","libx264","-crf","15","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for f in range(240):
    t=f/30; im=cv2.resize(cv2.imread(f"{D}/{f:04d}.png"),(OW,OH),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); c=C[f]; L=[]
    for q in P:
        a=t-q["t"]
        if a<0 or a>q["l"]: continue
        if q["k"]=="d": pos=q["p"]+q["v"]*(1-np.exp(-a*3.2))/3.2; pos[2]=max(.05,pos[2]); r=proj(c["m"],c["l"],pos); r and L.append((r[3],q,a,r,None))
        else:
            e=lambda s:np.array([*(q["p"]+q["v"]*s)[:2],max(0.01,q["p"][2]+q["v"][2]*s-4.9*s*s)]); r=proj(c["m"],c["l"],e(a)); r0=proj(c["m"],c["l"],e(max(0,a-.022))); r and r0 and L.append((r[3],q,a,r,r0))
    for z,q,a,r,r0 in sorted(L,key=lambda x:-x[0]):
        u=a/q["l"]
        if q["k"]=="d": add(im,r[0],r[1],q["s"]*(.5+1.6*u**.6)*r[2],TX[q["x"]],q["r"]+u*40,q["o"]*min(1,a/.06)*(1-u)**1.4,(150,163,170))
        elif abs(r[0])<3*OW and abs(r[1])<3*OH:
            w=max(1,int(q["s"]*r[2]*(1 if q["k"]=="c" else .35))); ov=im.copy() if 0 else im; col=(52,56,60) if q["k"]=="c" else tuple(np.array((120,200,255))*(1.0+.0*u)); cv2.line(ov,(int(r0[0]),int(r0[1])),(int(r[0]),int(r[1])),col,min(w,OW//60),cv2.LINE_AA)
    y=im/255; y=np.clip((y-.5)*1.06+.495,0,1); gl=cv2.GaussianBlur(np.clip(y-.9,0,1),(0,0),OW/60)*.5; y=np.clip(y+gl,0,1)*255+g.normal(0,2.2,(OH,OW,1)); ff.stdin.write(np.clip(y,0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()

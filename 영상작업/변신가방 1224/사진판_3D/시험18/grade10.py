"""v10 색: 필름 곡선, 밝은 곳 번짐, 렌즈 가장자리, 필름 알갱이. python grade10.py 입력폴더 출력폴더"""
import cv2,numpy as np,sys,os,glob
C=None
def lut(bp=.045,con=1.18,piv=.42):
    x=np.linspace(0,1,256); y=np.clip((x-bp)/(1-bp),0,1); y=np.where(y<piv,piv*(y/piv)**con,1-(1-piv)*((1-y)/(1-piv))**(1.04)); return (np.clip(y*.985+.004,0,1)*255).round().astype('u1')
L=lut()
def grade(a,f,grain=3.0):
    h,w=a.shape[:2]; a=cv2.LUT(a,L)
    q=cv2.resize(a,(w//4,h//4),interpolation=cv2.INTER_AREA); hi=np.clip(q.astype('f4')-205,0,50); k=w/1080
    b=cv2.GaussianBlur(hi,(0,0),5*k)*.16+cv2.GaussianBlur(hi,(0,0),16*k)*.10; b=cv2.resize(b,(w,h)).astype('u1'); a=cv2.add(a,b)
    global C
    if C is None or C.shape[:2]!=(h,w): y,x=np.mgrid[0:h,0:w]; r=((x/w-.5)**2*.8+(y/h-.5)**2)/.45; C=np.repeat((255*(1-.16*np.clip(r,0,1))).astype('u1')[...,None],3,2)
    a=cv2.multiply(a,C,scale=1/255)
    g=np.random.default_rng(f).normal(0,1,(h,w)).astype('f4'); g=cv2.GaussianBlur(g,(0,0),.62*max(k,.5)); g=g/g.std()*grain; lum=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); g=g*cv2.LUT(lum,np.interp(np.arange(256),[0,60,140,255],[.55,1,.75,.25]).astype('f4'))
    return cv2.add(a,cv2.merge([g]*3),dtype=cv2.CV_8U)
if __name__=="__main__":
    i,o=sys.argv[1:3]; os.makedirs(o,exist_ok=True)
    for p in sorted(glob.glob(i+"/*.png")): cv2.imwrite(f"{o}/{os.path.basename(p)}",grade(cv2.imread(p),int(os.path.basename(p)[:4])))

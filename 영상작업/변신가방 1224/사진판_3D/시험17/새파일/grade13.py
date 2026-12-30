"""저녁 색(용어 12: 색 보정)과 번짐. python grade13.py 입력폴더 출력폴더 [k n]   OFF=G 면 색 보정 없이"""
import cv2,numpy as np,sys,os,glob
C=None; LIFT=.75
def grade(a,f,grain=2.6):
    h,w=a.shape[:2]; k=w/1080; x=a.astype('f4')/255
    q=cv2.resize(x,(w//4,h//4),interpolation=cv2.INTER_AREA); hi=np.clip(q-.72,0,.28); b=cv2.GaussianBlur(hi,(0,0),6*k)*.55+cv2.GaussianBlur(hi,(0,0),22*k)*.45; x=x+cv2.resize(b,(w,h))        # 밝은 불빛 번짐
    l0=cv2.GaussianBlur((x@np.array([.114,.587,.299],'f4')),(0,0),7*k)[...,None]; x=x*(1+LIFT*np.exp(-np.clip(l0,0,1)*11))      # 가장 어두운 곳의 모양을 살림
    y=np.clip((x*1.22-.012)/.988,0,None); y=np.where(y<.34,.34*(np.maximum(y,0)/.34)**1.10,1-.66*np.clip((1-y)/.66,0,None)**1.10)      # 필름 곡선
    l=(y@np.array([.114,.587,.299],'f4'))[...,None]; sh=np.clip(1-l/.42,0,1); hl=np.clip((l-.38)/.5,0,1); y=y+sh*l*np.array([.16,.03,-.10],'f4')+hl*np.array([-.045,.004,.035],'f4')                    # 어두운 곳은 차갑게, 밝은 곳은 따뜻하게
    y=l+(y-l)*1.06
    global C
    if C is None or C.shape[:2]!=(h,w): yy,xx=np.mgrid[0:h,0:w]; r=((xx/w-.5)**2*.8+(yy/h-.5)**2)/.45; C=(1-.20*np.clip(r,0,1)).astype('f4')[...,None]
    y=y*C; g=cv2.GaussianBlur(np.random.default_rng(f).normal(0,1,(h,w)).astype('f4'),(0,0),.62*max(k,.5)); g=g/g.std()*grain/255*np.interp(l[...,0],[0,.25,.55,1],[.6,1,.75,.25]).astype('f4')
    return (np.clip(y+g[...,None],0,1)*255).round().astype('u1')
if __name__=="__main__":
    i,o=sys.argv[1:3]; k,n=(map(int,sys.argv[3:5]) if len(sys.argv)>4 else (0,1)); os.makedirs(o,exist_ok=True)
    for p in sorted(glob.glob(i+"/*.png"))[k::n]:
        d=f"{o}/{os.path.basename(p)}"
        if not os.path.exists(d): a=cv2.imread(p); cv2.imwrite(d,a if "G" in os.environ.get("OFF","") else grade(a,int(os.path.basename(p)[:4])))

"""python comp_장소.py 장소 결과.mp4 [장번호,장번호] : 배경 합성, 카메라 움직임, 끝을 원본 사진에 맞춤. 장번호를 주면 그림만 저장"""
import cv2,numpy as np,subprocess,sys,json
from align import rd
PL=sys.argv.pop(1)
W,H=928,1664; OW,OH=1080,1920; G=2; Y0,Y1=560,1330; OPEN0,END=.30,7.2
up=lambda a:cv2.resize(a,None,fx=G,fy=G,interpolation=cv2.INTER_LANCZOS4)
bg,bag,car=[up(rd(f"../{PL}/{f}")) for f in("빈배경.png","가방_닫힘.png","차_있음.png")]
lm=np.zeros((H,W),np.uint8)
for p in([(440,929),(455,912),(491,898),(545,884),(575,880),(583,883),(560,910),(524,951),(472,956)],[(122,908),(132,893),(122,872),(107,859),(99,860),(68,917),(86,928)]): cv2.fillPoly(lm,[np.array(p)],255)
lm=cv2.GaussianBlur(up(lm),(0,0),3)[...,None]/255.; off=(car*(1-lm*.62)).astype(np.uint8)
glow=cv2.GaussianBlur((car*(lm*(car.max(2,keepdims=True)>215))).astype(np.float32),(0,0),26)*1.5
RAMP=np.clip((Y1-20-np.arange(Y0,Y1,1/G))/170,0,1)[:,None,None]
CA=up(cv2.imread("car_a.png",0))[Y0*G:Y1*G].astype(np.float32)[...,None]/255; CUT=np.zeros_like(CA); CUT[(683-Y0)*G:(712-Y0)*G,372*G:560*G]=1; CUT=CUT*(1-CA)
ez=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(min(1,max(0,x)))
HIT=[(.85,3.5),(1.45,2.5),(2.35,4)]+[(t+1.2,1.8) for t in(2.10,2.25,2.45,2.95,3.40,3.65,3.95)]+[(5.20,3)]
rng=np.random.default_rng(1); gr=[cv2.GaussianBlur(rng.normal(0,1,(OH,OW,1)).astype(np.float32),(0,0),.7)[...,None] for _ in range(6)]
def smooth(t,s): return sum(np.sin(t*f+s*p)*a for f,p,a in((1.1,1.3,1),(2.3,2.1,.5),(4.1,.7,.18)))
def frame(fr):
    t=fr/30
    if t<.10: v=bag.copy()
    else:
        r=cv2.imdecode(np.fromfile(f"../../사진판_3D/frames/{min(fr,round(6.0*30)):04d}.png",np.uint8),-1); r=cv2.resize(r,(W*G,(Y1-Y0)*G),interpolation=cv2.INTER_CUBIC).astype(np.float32); a=r[...,3:]/255*RAMP; a=a*(1-CUT*min(1,max(0,(t-4.78)/.07))); v=bg.copy(); s=v[Y0*G:Y1*G]; v[Y0*G:Y1*G]=np.clip(r[...,:3]*a+s*(1-a),0,255)
        k=1-ez((t-.10)/.2)
        if k>0: v=cv2.addWeighted(v,1-k,bag,k,0)
        k=ez((t-5.40)/.42)
        if k>0: v=cv2.addWeighted(v,1-k,off,k,0)
        k=min(1,max(0,(t-5.86)/.07))
        if k>0:
            fl=1+1.6*np.exp(-max(0,t-5.93)*7); v=np.clip(cv2.addWeighted(v,1-k,car,k,0).astype(np.float32)+glow*k*(.25*fl),0,255).astype(np.uint8)
    z=1.62-.60*ez((t-.50)/1.55)+.05*ez((t-5.2)/2.2); cx=474+(464-474)*ez((t-.50)/1.55); cy=948+(905-948)*ez((t-.50)/1.55)
    q=sum(a*np.exp(-(t-h)*11)*np.sin((t-h)*62) for h,a in HIT if t>=h); w=W/z*.985; h=w*OH/OW; x=cx-w/2+smooth(t,1)*1.3; y=cy-h/2+smooth(t,2)*1.3+q*.55
    x=min(max(0,x),W-w); y=min(max(0,y),H-h); M=np.float32([[OW/(w*G),0,-x*OW/w],[0,OH/(h*G),-y*OH/h]]); o=cv2.warpAffine(v,M,(OW,OH),flags=cv2.INTER_AREA if w*G>OW*1.5 else cv2.INTER_CUBIC)
    return np.clip(o+gr[fr%6]*2.6,0,255).astype(np.uint8)
if len(sys.argv)>2:
    for i in sys.argv[2].split(","): cv2.imwrite(f"c_{int(i):03d}.png",frame(int(i)))
else:
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{OW}x{OH}","-r","30","-i","-","-c:v","libx264","-crf","15","-preset","slow","-pix_fmt","yuv420p",sys.argv[1]],stdin=subprocess.PIPE)
    for fr in range(-18,round(END*30)): p.stdin.write(frame(fr).tobytes())
    p.stdin.close(); p.wait()

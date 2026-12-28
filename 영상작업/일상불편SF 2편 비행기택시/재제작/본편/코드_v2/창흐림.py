# 창흐림.py : 4번 뒤 장면 두 앞창에 비친 나뭇잎 상을 흐리게(오래된 유리처럼). 창 자리는 입체에서 프레임마다 잰다. c4b_j -> c4b_j2
import sys,os,math,subprocess,cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import 입체 as I
c=I.CAM["4b"]; e=np.array(c["eye"],float); f=np.array(c["look"],float)-e; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); q=math.tan(math.radians(c["hfov"]/2))
def pr(p): v=np.array(p)-e; z=v@f; return ((v@r)/z/q*360+360,-(v@u)/z/q*360+640+110)
def rr(hx,hz,rd): return [(sx*(hx-rd)+rd*math.cos(a),sz*(hz-rd)+rd*math.sin(a)) for sx,sz,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in [math.radians(a0+90*i/8) for i in range(9)]]
v=cv2.VideoCapture("_작업_v2/폄/c4b_j.mp4"); p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","fast","-pix_fmt","yuv420p","_작업_v2/폄/c4b_j2.mp4"],stdin=-1); n=0
while 1:
    k,x=v.read()
    if not k: break
    b=[o for o in I.POSE["4b"](n).o if o[0]=="body"][0][3]; x=x.astype(np.float32)
    for cx in (-1.35,1.35):
        P=np.float32([pr((b[0]+cx+dx,b[1]-1.0+.02,b[2]+1.28+dz)) for dx,dz in rr(.375,.335,.09)]); m=np.zeros((1280,720),np.uint8); cv2.fillPoly(m,[np.round(P*16).astype(np.int32)],255,cv2.LINE_AA,4); m=m.astype(np.float32)/255
        s=15 if cx<0 else 8; w=cv2.GaussianBlur(m,(0,0),s)+1e-3; y=cv2.GaussianBlur(x*m[...,None],(0,0),s)/w[...,None]; a=cv2.GaussianBlur(m,(0,0),1.2)[...,None]*m[...,None]*.88; x=x*(1-a)+y*a
        if len(sys.argv)>1: cv2.polylines(x,[np.round(P).astype(np.int32)],True,(0,0,255),1)
    p.stdin.write(x.clip(0,255).round().astype(np.uint8).tobytes()); n+=1
p.stdin.close(); p.wait()

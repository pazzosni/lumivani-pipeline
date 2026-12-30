"""전조등 빛 번짐: python lamp13.py 입력폴더 출력폴더. 486장부터 lamp.json(전조등의 화면 자리)과 그 둘레의 실제 밝은 픽셀을 써서 번짐을 더한다. 가려진 등은 밝은 픽셀이 없어 저절로 약해진다. OFF=V 면 끔"""
import cv2,numpy as np,json,os,sys
H=os.path.dirname(os.path.abspath(__file__)); L=json.load(open(os.path.join(H,"lamp.json"))); R0=1.9
def raw(a,f):
    h,w=a.shape[:2]; out=[]
    for x,y,d,e in L[str(f)]:
        cx,cy=x*w,(1-y)*h; r=w*.42/max(d,1)*1.35; x0,x1,y0,y1=[int(v) for v in(max(0,cx-r),min(w,cx+r),max(0,cy-r*.9),min(h,cy+r*.7))]; s=0.; c=(cx,cy)
        if x1-x0>4 and y1-y0>4:
            p=a[y0:y1,x0:x1].astype("f4"); g=np.clip((p.min(2)-120)/90,0,1); s=float(np.clip(g.sum()/(r*r)*38,0,1))
        out.append((cx,cy,r,s,min(1,e/160) if e else 0.))
    return out
def ease(f,f0): return 0. if f<f0 else float(np.interp(f-f0,[0,2,3,5,9],[0,1,.35,1,.9]))
def lamp(a,f,S):
    if f<486 or "V" in os.environ.get("OFF",""): return a
    h,w=a.shape[:2]; q=cv2.resize(a,(w//2,h//2),interpolation=cv2.INTER_AREA).astype("f4")/255; G=np.zeros((h//2,w//2,3),"f4"); yy,xx=np.mgrid[0:h//2,0:w//2].astype("f4"); xx=xx*2+1; yy=yy*2+1
    for cx,cy,r,s,e in S:
        if s*e<=.01: continue
        dx,dy=(xx-cx)/r,(yy-cy)/r; d2=dx*dx+dy*dy
        g=2.2*np.exp(-d2/.022)+.75/(1+d2/.10)**1.4*np.exp(-d2/9)+.30*np.exp(-np.abs(dx)/1.8)*np.exp(-(dy/.045)**2)
        G+=(g*s*e)[...,None]*np.array([1.,.93,.84],"f4")
    G=cv2.resize(G,(w,h)); x=a.astype("f4")/255; return ((1-(1-x)*np.exp(-G))*255).clip(0,255).round().astype("u1")
if __name__=="__main__":
    i,o=sys.argv[1:3]; os.makedirs(o,exist_ok=True); F=range(486,605); I={f:cv2.imread(f"{i}/{f:04d}.png") for f in F if os.path.exists(f"{i}/{f:04d}.png")}
    A={f:raw(a,f) for f,a in I.items()}
    for f,a in I.items():                                 # 컷 안에서 앞뒤 2장 평균(깜박임 방지)
        c=[c_ for c_ in(486,503,521,605) if c_<=f][-1]; n=[k for k in range(f-2,f+3) if k in A and [c_ for c_ in(486,503,521,605) if c_<=k][-1]==c]
        S=[(*A[f][j][:3],np.mean([A[k][j][3] for k in n]),A[f][j][4]) for j in range(2)]; cv2.imwrite(f"{o}/{f:04d}.png",lamp(a,f,S))

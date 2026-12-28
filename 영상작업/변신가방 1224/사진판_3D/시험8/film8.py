"""캐리어 -> 슈퍼카 변신 시험 8. film7 의 부품과 순서를 그대로 쓰고, 더 천천히(약 1.7배) 기계답게 움직인다.
사용: OUT=폴더 python film8.py 시작 끝 간격 폭 샘플 [gpu]      (555장 = 18.5초, 30fps)
편집에서 늘리지 않고, 컷마다 장수를 늘려 그 시각의 자세를 직접 렌더한다(떨림 방지 규칙)."""
import os,sys
import cv2,numpy as np
# 윈도우의 cv2 는 한글 경로를 못 읽으므로 파이썬으로 읽고 쓴다
def _rd(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
def _wr(p,im,q=None):
    b=cv2.imencode(os.path.splitext(p)[1],im,q or [])[1]; tmp=p+f".{os.getpid()}"; b.tofile(tmp); os.replace(tmp,p); return True
cv2.imread,cv2.imwrite=_rd,_wr
_H8=os.path.dirname(os.path.abspath(__file__)); __file__=os.path.join(_H8,"film7.py")
exec(compile(open(__file__,encoding="utf-8").read().split('if __name__=="__main__":\n    a,b')[0],"film7.py","exec"))
# ---- 움직임: 모터가 일정한 속도로 밀고, 다 와서 잠깐 멈춘 뒤, 철컥 물린다 ----
_ezs=ez
def ez(x):
    a=.15; x=min(1,max(0,x)); v=1/(1-a)
    return v*x*x/(2*a) if x<a else 1-v*(1-x)**2/(2*a) if x>1-a else v*(x-a/2)
def kf(t,K):                                           # 카메라와 힘을 받는 움직임은 부드러운 곡선 그대로
    if t<=K[0][0]: return K[0][1]
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); m=b[2] if len(b)>2 else "s"; u={"s":_ezs(u),"in":u**2.6,"out":1-(1-u)**3,"l":u,"b":1+2.4*(u-1)**3+1.4*(u-1)**2}[m]; A,B_=a[1],b[1]
            return tuple(lerp(p,q,u) for p,q in zip(A,B_)) if isinstance(A,tuple) else lerp(A,B_,u)
    return K[-1][1]
def pin(t,t0,d):
    u=min(1,max(0,(t-t0)/d)); return .90*ez(u/.66) if u<.66 else .90 if u<.80 else .90+.10*((u-.80)/.20)**2
# ---- 컷마다 장수 ----
CN=[33,41,50,78,50,57,49,53,25,17,18,84]; CT=list(CUT)+[12.80]; F0=[sum(CN[:i]) for i in range(len(CN)+1)]; NF8=F0[-1]
def tau(f):
    i=max(k for k in range(len(CN)) if f>=F0[k]); return CT[i]+(f-F0[i])/CN[i]*(CT[i+1]-CT[i])
def out_time(t):                                       # film7 시각 -> 영상 시각(소리 맞출 때 쓴다)
    i=max(k for k in range(len(CN)) if t>=CT[k]-1e-9); return (F0[i]+(t-CT[i])/(CT[i+1]-CT[i])*CN[i])/30
def shot8(f,out):
    i=max(k for k in range(len(CN)) if f>=F0[k]); t=tau(f)+1e-6; r=(CT[i+1]-CT[i])/CN[i]; s0=.25*r; pq={}
    for o in ALL+[co]: o.animation_data_clear()
    d0=0 if f==F0[i] else s0; d1=0 if f==F0[i+1]-1 else s0
    for fr,dt in((0,-d0),(2,d1),(1,0)):
        pose7(t+dt); bpy.context.view_layer.update()
        for o in ALL+[co]:
            if o.hide_render: continue
            q=o.rotation_quaternion.copy()
            if o in pq and pq[o].dot(q)<0: q.negate(); o.rotation_quaternion=q
            pq[o]=q; [o.keyframe_insert(c,frame=fr) for c in("location","rotation_quaternion","scale")]
    for o in ALL+[co]:
        for c in fcs(o):
            for k in c.keyframe_points: k.interpolation="LINEAR"
    S.frame_set(1); S.render.use_motion_blur=True; S.render.motion_blur_shutter=1.0; S.render.filepath=out; bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    if sys.argv[1]=="ev":                               # 소리용 시각표
        import json; json.dump(dict(ev=sorted([out_time(t_),float(p[1]),float(s_)] for t_,p,s_ in EV if t_<12.7),map=[[c,out_time(c)] for c in np.arange(0,12.7,.01).round(2).tolist()]),open(os.path.join(_H8,"ev8.json"),"w")); sys.exit()
    a,b,st,w,sp=map(int,sys.argv[1:6]); d=os.path.join(_H8,os.environ.get("OUT","f8")); os.makedirs(d,exist_ok=True); setup(w,round(w*16/9),sp,"gpu" in sys.argv); S.render.film_transparent=False; S.cycles.max_bounces=4; S.cycles.transparent_max_bounces=64; S.render.use_persistent_data=True
    for f in range(a,min(b,NF8),st):
        o=os.path.join(d,f"{f:04d}.png")
        if os.path.exists(o): continue
        q=time.time(); shot8(f,o); print(f,round(time.time()-q,1),flush=True)

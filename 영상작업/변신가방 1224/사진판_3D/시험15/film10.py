"""캐리어 -> 슈퍼카 변신 시험 8. film7 의 부품과 순서를 그대로 쓰고, 더 천천히(약 1.7배) 기계답게 움직인다.
사용: OUT=폴더 python film8.py 시작 끝 간격 폭 샘플 [gpu]      (605장 = 20.17초, 30fps)
편집에서 늘리지 않고, 컷마다 장수를 늘려 그 시각의 자세를 직접 렌더한다(떨림 방지 규칙)."""
import os,sys
import cv2,numpy as np
# 윈도우의 cv2 는 한글 경로를 못 읽으므로 파이썬으로 읽고 쓴다
def _rd(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
def _wr(p,im,q=None):
    b=cv2.imencode(os.path.splitext(p)[1],im,q or [])[1]; tmp=p+f".{os.getpid()}"; b.tofile(tmp); os.replace(tmp,p); return True
cv2.imread,cv2.imwrite=_rd,_wr
_H8=os.path.dirname(os.path.abspath(__file__)); __file__=os.path.join(_H8,"film7.py")
exec(compile(open(__file__,encoding="utf-8").read().split('if __name__=="__main__":\n    a,b')[0].replace("o.hide_render or abs(x-g6)>.055","True"),"film7.py","exec"))
# (위 replace: 유리 앞머리의 빛줄은 느린 속도에서 지붕 위에 뜬 철사처럼 보여 뺐다)
# ---- 배경: 사진 밖으로 벗어난 곳이 가로줄로 늘어지지 않게 한다 ----
G8=(-9.,6.,-8.,18.,160)                                   # 바닥 그림이 덮는 범위(차선에서 옆으로, 차선 방향으로)와 1m당 픽셀
def gframe():
    def g(px): r=ray(np.array(px,float)); return cam[1:4]+r*(-cam[3]/r[:,2])[:,None]
    q=g([[545,1320],[905,960]]); d=(q[1]-q[0]); d[2]=0; d/=np.linalg.norm(d); return q[0],d,np.array([d[1],-d[0],0])
def fix_bg():
    o,d,e=gframe(); me=PG.data; X=np.array([v.co for v in me.vertices]); vi=np.array([l.vertex_index for l in me.loops]); w0,w1,a0,a1,_=G8
    uv=me.uv_layers.new(name="g8"); u=np.stack([((X-o)@d-a0)/(a1-a0),1-((X-o)@e-w0)/(w1-w0)],1)[vi]; uv.data.foreach_set("uv",u.astype(np.float32).ravel())
    n=me.materials[0].node_tree; T=[k for k in n.nodes if k.type=="TEX_IMAGE"][0]; hs=[k for k in n.nodes if k.type=="HUE_SAT"][0]
    U0=n.nodes.new("ShaderNodeUVMap"); U0.uv_map=me.uv_layers[0].name; n.links.new(U0.outputs[0],T.inputs[0])
    U1=n.nodes.new("ShaderNodeUVMap"); U1.uv_map="g8"; T1=n.nodes.new("ShaderNodeTexImage"); T1.image=bpy.data.images.load(HERE+"/GND8.png"); T1.image.alpha_mode="CHANNEL_PACKED"; T1.extension="MIRROR"; n.links.new(U1.outputs[0],T1.inputs[0])
    mx=n.nodes.new("ShaderNodeMixRGB"); n.links.new(T1.outputs[1],mx.inputs[0]); n.links.new(T.outputs[0],mx.inputs[1]); n.links.new(T1.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],hs.inputs["Color"])
    Y=np.array([v.co for v in PW.data.vertices]); p,_=proj(cam,Y); p=np.nan_to_num(p); vi=np.array([l.vertex_index for l in PW.data.loops]); u=np.stack([(p[vi,0]+.5)/W,np.clip(1-(p[vi,1]+.5)/H,.002,.998)],1); PW.data.uv_layers[0].data.foreach_set("uv",u.astype(np.float32).ravel())
    for n_ in PW.data.materials[0].node_tree.nodes:      # 건물은 사진 가장자리에서 거울처럼 이어 붙인다
        if n_.type=="TEX_IMAGE": n_.extension="MIRROR"
fix_bg()
def ground_ao():                                      # 바닥에 닿은 그늘: 부품이 떠 보이지 않게
    n=PG.data.materials[0].node_tree; b=n.nodes["Principled BSDF"]; src=b.inputs["Base Color"].links[0].from_socket; ao=n.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples=8; ao.inputs["Distance"].default_value=.75
    p=n.nodes.new("ShaderNodeMath"); p.operation="POWER"; p.inputs[1].default_value=1.5; n.links.new(ao.outputs["AO"],p.inputs[0]); mx=n.nodes.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.blend_type="MULTIPLY"; mx.inputs[0].default_value=1; n.links.new(src,mx.inputs[6]); n.links.new(p.outputs[0],mx.inputs[7]); n.links.new(mx.outputs[2],b.inputs["Base Color"])
ground_ao()
for o in set(MINE)|SUITE|set(SH_)|{WING,DIF,SPL}:     # 둥근 면은 둥글게(각진 면이 보이던 것)
    if o.type=="MESH" and len(o.data.polygons)>6 and o.name[:3] not in("man","s7"): o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(34)); o.data.update()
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
CN=[33,41,50,78,50,57,49,53,75,17,18,84]; CT=list(CUT)+[12.80]; F0=[sum(CN[:i]) for i in range(len(CN)+1)]; NF8=F0[-1]
HOLD=47                                                 # 유리 컷 앞부분: 시간을 세워 두고 천장이 밀려와 잠기는 장수
def tau(f,cut=None):
    i=max(k for k in range(len(CN)) if f>=F0[k]) if cut is None else cut; x=f-F0[i]
    if i==8: return 8.3005 if x<HOLD else 8.3005+(x-HOLD)/(CN[8]-HOLD)*(CT[9]-8.3005)
    return CT[i]+x/CN[i]*(CT[i+1]-CT[i])
ROOF=[o for o,tl,mir,s_ in OB if tl["p"]=="roof"]; RARM=ARM7[[g for g in PAN if g[0]=="roof"][0]]; _cam9=camera7; TCAM=[None]
def camera7(t): return _cam9(t if TCAM[0] is None else TCAM[0])
def roof9(x):
    """x: 유리 컷에서 지난 장수. 뒤에서 뼈대를 타고 일정하게 밀려와(0~27) 멈추고(~33) 내려앉아 잠긴다(~39)"""
    u=ez(min(1,max(0,x/27))); d=min(1,max(0,(x-33)/5))**2; a=x-38; b=-.010*math.exp(-a*.35)*math.sin(a*1.1) if a>0 else 0
    return Tr(-1.45*(1-u),0,.34*(1-u)+.10*(1-d)+b)@about((-.72,0,1.03),RY(7*(1-u)+2.2*(1-d))),d,u
SWAP9=False                                            # 이 컷에서는 끝까지 같은 천장을 쓴다(중간에 바꿔 끼우면 뚝 바뀌어 보인다)
def pose9(f,cut):
    x=f-F0[8]; TCAM[0]=(CT[8]+.0005+max(0,x)/CN[8]*(CT[9]-CT[8]-.001)) if cut==8 else None; pose7(tau(f,cut)+1e-6)
    if cut==8:
        m,d,u=roof9(x); NL.energy=0                       # 파란 점조명이 천장에 비쳐 점으로 보였다
        for o in ROOF: hide(o,not SWAP9)
        for o,r,h in zip(RARM,(1,1,1),(0,0,0)): hide(o,d>=1)
        [hide(q,SWAP9) for q in CLR]; [key(q,m) for q in CLR]
        for o,tl,mir,s_ in OB:                        # 유리: 조각이 번쩍 생기지 않고, 앞유리는 보닛 밑에서 비탈을 타고 올라오고 옆 유리는 문에서 올라온다
            if tl["p"] not in GLS: continue
            wn=tl["p"]=="window"; u=ez(min(1,max(0,(x-(48 if wn else 44))/(20 if wn else 23)))); hide(o,u<=0); o.color=(.62,0,0,1)
            if wn: c_=V(tuple(o.data.vertices[0].co)); key(o,Tr(0,-math.copysign(.03,c_.y)*(1-u),-.42*(1-u)))
            else: g_=PN["glass"]["n"]; d_=V((float(g_[2]),0,-abs(float(g_[0])))).normalized(); key(o,Tr(d_*(1.08*(1-u)))@Tr(0,0,-.03*(1-u)))
        if d<1:                                       # 천장을 받쳐 미는 팔 한 쌍
            p=V((-1.05,.34,.72)); q=m@V((-.45,.34,1.03)); e=(p+q)/2+V((0,0,.10)); aim(RARM[0],p,e); aim(RARM[1],e,q); key(RARM[2],Tr(e))
def out_time(t):                                       # film7 시각 -> 영상 시각(소리 맞출 때 쓴다)
    i=max(k for k in range(len(CN)) if t>=CT[k]-1e-9); return (F0[8]+HOLD+(t-8.3005)/(CT[9]-8.3005)*(CN[8]-HOLD))/30 if i==8 and t>8.3005 else (F0[i]+(t-CT[i])/(CT[i+1]-CT[i])*CN[i])/30
def shot8(f,out):
    i=max(k for k in range(len(CN)) if f>=F0[k]); s0=.25; pq={}
    for o in ALL+[co]: o.animation_data_clear()
    d0=0 if f==F0[i] else s0; d1=0 if f==F0[i+1]-1 else s0
    for fr,dt in((0,-d0),(2,d1),(1,0)):
        pose9(f+dt,i); bpy.context.view_layer.update()
        for o in ALL+[co]:
            if o.hide_render: continue
            q=o.rotation_quaternion.copy()
            if o in pq and pq[o].dot(q)<0: q.negate(); o.rotation_quaternion=q
            pq[o]=q; [o.keyframe_insert(c,frame=fr) for c in("location","rotation_quaternion","scale")]
    for o in ALL+[co]:
        for c in fcs(o):
            for k in c.keyframe_points: k.interpolation="LINEAR"
    S.frame_set(1); S.render.use_motion_blur=True; S.render.motion_blur_shutter=1.0; S.render.filepath=out; bpy.ops.render.render(write_still=True)
exec(compile(open(os.path.join(_H8,'look10.py'),encoding='utf-8').read(),'look10.py','exec'))
if __name__=="__main__":
    if sys.argv[1]=="ev":                               # 소리용 시각표
        import json; json.dump(dict(ev=sorted([out_time(t_),float(p[1]),float(s_)] for t_,p,s_ in EV if t_<12.7),map=[[c,out_time(c)] for c in np.arange(0,12.7,.01).round(2).tolist()]),open(os.path.join(_H8,"ev9.json"),"w")); sys.exit()
    a,b,st,w,sp=map(int,sys.argv[1:6]); d=os.path.join(_H8,os.environ.get("OUT","f8")); os.makedirs(d,exist_ok=True); setup(w,round(w*16/9),sp,"gpu" in sys.argv); S.render.film_transparent=False; S.cycles.max_bounces=4; S.cycles.transparent_max_bounces=64; S.render.use_persistent_data=True
    for f in range(a,min(b,NF8),st):
        o=os.path.join(d,f"{f:04d}.png")
        if os.path.exists(o): continue
        q=time.time(); shot8(f,o); print(f,round(time.time()-q,1),flush=True)

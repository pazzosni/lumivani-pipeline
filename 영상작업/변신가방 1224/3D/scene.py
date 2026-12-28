import sys; sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import bpy,math,random,os; from mathutils import Vector as V,Matrix as M,Quaternion as Q
from mathutils.geometry import tessellate_polygon as M_tess
import rig; from rig import ease,T,N
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; FPS=30; S.render.fps=FPS
I=M.Identity(4)
def Tr(x,y=0,z=0): return M.Translation((x,y,z))
def R(a,ax): return M.Rotation(a,4,ax)
def mat(n,c,met,r,em=0,coat=0,ec=(1,.30,.04),aniso=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    for k,v in (("Base Color",(*c,1)),("Metallic",met),("Roughness",r),("Coat Weight",coat),("Coat Roughness",.06),("Anisotropic",aniso)): b.inputs[k].default_value=v
    if em: b.inputs["Emission Color"].default_value=(*ec,1); b.inputs["Emission Strength"].default_value=em
    elif met>.5:   # 미세한 결과 지문 같은 얼룩: 실사 느낌
        no=nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=9; no.inputs["Detail"].default_value=8; mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value=max(.05,r-.03); mr.inputs["To Max"].default_value=r+.05
        nt.links.new(no.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],b.inputs["Roughness"])
    return m
MT=dict(body=mat("body",(.20,.205,.215),1,.20,0,.5),glass=mat("glass",(.004,.005,.007),0,.03,0,1),dark=mat("dark",(.022,.023,.026),.4,.45),tail=mat("tail",(.03,.03,.03),.5,.35),tire=mat("tire",(.016,.016,.016),0,.78),
 rim=mat("rim",(.06,.06,.065),1,.28),steel=mat("steel",(.42,.43,.45),1,.22),org=mat("org",(1,.3,.05),0,.4,5),red=mat("red",(1,.05,.02),0,.4,4,0,(1,.03,.01)),bag=mat("bag",(.27,.275,.285),.95,.36,0,.1),inner=mat("inner",(.03,.03,.033),.6,.5)); MT["light"]=MT["body"]; MT["wht"]=mat("wht",(1,1,1),0,.3,14,0,(.85,.93,1))
def obj(n,me,m,bev=.003,par=None):
    o=bpy.data.objects.new(n,me); S.collection.objects.link(o); me.materials.append(m)
    if bev: b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=2; b.limit_method="ANGLE"
    return o
def box(n,s,m,bev=.003,c=(0,0,0)):
    x,y,z=[a/2 for a in s]; v=[(c[0]+i*x,c[1]+j*y,c[2]+k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); return obj(n,me,m,bev)
def cyl(n,r,h,m,seg=40,bev=.002):   # 축 = x, 0..h
    v=[];f=[]
    for k in(0,1):
        for i in range(seg): a=2*math.pi*i/seg; v.append((k*h,r*math.cos(a),r*math.sin(a)))
    f=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]+[tuple(range(seg))[::-1],tuple(range(seg,2*seg))]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); o=obj(n,me,m,bev); 
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    return o
ANIM=[]   # (물체, t->행렬)
def an(o,f): ANIM.append((o,f)); return o
def seg(t,a,b): return ease((t-a)/(b-a))
def spring(t,t0,amp,fr=3.2,dm=5): return 0 if t<t0 else amp*math.exp(-dm*(t-t0))*math.sin(2*math.pi*fr*(t-t0))
# ---- 시간표(초). 0 = 버튼이 눌린 순간
OPEN=(.35,.95); RAIL=(1.05,1.8); AXLE=(1.45,2.05); LIFT=(2.05,2.6); WHEEL=(2.45,3.15); JACK=(3.2,3.5); TILE=3.0; END=6.6
BW,BH,BT=.56,.42,.21   # 가방: 폭(y) 높이(z) 두께(x)
def chass(t): # 뼈대 높이: 바닥 -> 들어올림 -> 바퀴로 내려앉음
    z=-.17+ .23*seg(t,*LIFT)-.06*seg(t,3.15,3.3)+spring(t,3.3,-.022)+spring(t,5.95,-.014,2.6,4)
    return Tr(0,0,z)
# 가방 두 짝: 아래 경첩으로 앞뒤로 넘어가 바닥판이 된다
for s in (1,-1):
    pts=[]
    sh=[box("sh%d"%s,(.012,BW,BH),MT["bag"],.005,(s*(BT/2-.006),0,BH/2))]+[box("shs%d%d"%(s,j),(BT/2-.004,.012,BH),MT["bag"],.005,(s*BT/4,j*(BW/2-.006),BH/2)) for j in(1,-1)]+[box("sht%d%d"%(s,j),(BT/2-.004,BW,.012),MT["bag"],.005,(s*BT/4,0,BH/2+j*(BH/2-.006))) for j in(1,-1)]+[box("in%d"%s,(.02,BW-.05,BH-.05),MT["inner"],.004,(s*(BT/2-.024),0,BH/2))]
    sh.append(box("or%d"%s,(.004,BW+.002,.006),MT["org"],0,(s*.003,0,BH-.004)))
    for j in (1,-1): sh.append(box("lt%d%d"%(s,j),(.05,.05,.014),MT["steel"],.003,(s*.03,j*.17,BH+.006)))
    for k in range(4): sh.append(box("rib%d%d"%(s,k),(.012,BW-.10,.014),MT["steel"],.003,(s*(BT/2-.04),0,.07+.09*k)))
    f=lambda t,s=s: Tr(s*(BT/2)*seg(t,*OPEN)*.2,0,0)@Tr(s*BT/2,0,0)@R(s*(math.pi/2)*(seg(t,*OPEN))+s*spring(t,OPEN[1]-.05,-.05,4,7),"Y")@Tr(-s*BT/2,0,0)
    for o in sh: an(o,f)
SHF=lambda t: Tr((BT/2)*seg(t,*OPEN)*.2,0,0)@Tr(BT/2,0,0)@R((math.pi/2)*seg(t,*OPEN)+spring(t,OPEN[1]-.05,-.05,4,7),"Y")@Tr(-BT/2,0,0)
# 손잡이: 한쪽 짝에 붙어 접힌다
hd=[box("h1",(.026,.15,.022),MT["dark"],.009,(0,0,BH+.062)),box("h2",(.02,.018,.06),MT["dark"],.006,(0,.066,BH+.03)),box("h3",(.02,.018,.06),MT["dark"],.006,(0,-.066,BH+.03))]
bt=cyl("btn",.02,.014,MT["org"]); 
for o in hd: an(o,lambda t:SHF(t)@Tr(.03,0,0))
an(bt,lambda t:SHF(t)@Tr(.05,.215,BH-.002-.008*seg(t,-.06,0)+.006*seg(t,.1,.2))@R(-math.pi/2,"Y"))
CORE=.24   # 심장부 높이(뼈대 좌표계, 최종 높이 기준)
core=[box("core",(.13,.44,.20),MT["inner"],.012,(0,0,CORE+.08)),box("core2",(.15,.36,.05),MT["steel"],.008,(0,0,CORE+.02)),box("core3",(.135,.30,.012),MT["org"],0,(0,0,CORE+.12))]
for o in core: an(o,lambda t:chass(t))
# 앞뒤로 뻗는 3단 레일 (통 속에서 통이 나온다)
XF,XR=1.42,-1.35
def reach(t,s): return (abs(XF if s>0 else XR)-.05)*seg(t,*RAIL)
for s in (1,-1):
    for y in (.13,-.13):
        for k in range(4):
            L=.38; w=.054-.010*k; b=box("rail%d%d%.1f"%(k,s,y),(L,w,w),MT["steel" if k%2 else "rim"],.004,(L/2,0,0)); 
            an(b,lambda t,s=s,y=y,k=k,L=L: chass(t)@Tr(0,y,CORE+.04*(1-seg(t,.7,1.0)))@R(0 if s>0 else math.pi,"Z")@R(-math.pi/2*(1-seg(t,.7,1.05)),"Y")@Tr(-.20*(1-seg(t,*RAIL))+max(0,(reach(t,s)-L+.03))*(k/3)*1.0,0,0))
        c=box("cap%d%.1f"%(s,y),(.05,.07,.07),MT["dark"],.008); an(c,lambda t,s=s,y=y: chass(t)@Tr(s*(reach(t,s)+.02),y*.8,CORE))
# 가로 축: 바퀴 허브를 밀어낸다
HUB=.355
def hub(t,s,y): return chass(t)@Tr(s*(reach(t,s)+.05*seg(t,*RAIL)+.02),y*(.10+.735*seg(t,*AXLE)),CORE+(HUB-CORE)*seg(t,*LIFT))@M.Scale(.42+.58*seg(t,RAIL[0]+.1,AXLE[1]),4)
for s in (1,-1):
    for y in (1,-1):
        for k in range(3):
            L=.30; b=cyl("ax%d%d%d"%(k,s,y),.030-.006*k,L,MT["steel" if k!=1 else "rim"]); an(b,lambda t,s=s,y=y,k=k,L=L: hub(t,s,y)@R(-y*math.pi/2,"Z")@Tr(.0+max(0,(.70*seg(t,*AXLE)-L+.1))*(k/2),0,0)@Tr(0,0,0))
        # 부채처럼 펴지는 바퀴: 12조각이 겹쳐 있다가 축을 돌며 원이 된다
        n=12
        for k in range(n):
            a0=-math.pi/n+.004; a1=-a0; r0,r1=.268,.355; W=.125; v=[];q=5
            for x in (-W,W):
                for rr in (r0,r1):
                    for i in range(q+1): a=a0+(a1-a0)*i/q; e=.0 if rr==r0 else (.012 if i in(0,q) else 0); v.append((rr*math.cos(a),x,rr*math.sin(a)))
            m=q+1; ix=lambda X,Rr,i:(X*2+Rr)*m+i; f=[]
            for i in range(q):
                f+=[(ix(0,0,i),ix(0,0,i+1),ix(0,1,i+1),ix(0,1,i)),(ix(1,0,i),ix(1,1,i),ix(1,1,i+1),ix(1,0,i+1)),(ix(0,1,i),ix(0,1,i+1),ix(1,1,i+1),ix(1,1,i)),(ix(0,0,i),ix(1,0,i),ix(1,0,i+1),ix(0,0,i+1))]
            f+=[(ix(0,0,0),ix(0,1,0),ix(1,1,0),ix(1,0,0)),(ix(0,0,q),ix(1,0,q),ix(1,1,q),ix(0,1,q))]
            me=bpy.data.meshes.new("ty"); me.from_pydata(v,[],f); ty=obj("ty%d%d%d"%(s,y,k),me,MT["tire"],.008)
            parts=[ty,box("sp%d%d%d"%(s,y,k),(.235,.028,.030),MT["rim"],.006,(.15,y*.085,0)),box("li%d%d%d"%(s,y,k),(.010,.012,.128),MT["org"],.002,(.262,y*.124,0)),box("bk%d%d%d"%(s,y,k),(.02,.20,.132),MT["rim"],.003,(.262,0,0))]
            def wf(t,s=s,y=y,k=k,n=n):
                u=seg(t,*WHEEL); ex=seg(t,WHEEL[0]-.25,WHEEL[0]+.25)      # 먼저 바퀴살이 뻗고(반지름), 그다음 부채처럼 돈다
                ang=math.pi/2+(2*math.pi*k/n)*u
                return hub(t,s,y)@Tr(0,y*.04,0)@R(-ang,"Y")@Tr(-.20*(1-ex),y*(-.02)*0,0)
            for o in parts: an(o,wf)
        h=cyl("hb%d%d"%(s,y),.055,.16,MT["rim"]); an(h,lambda t,s=s,y=y: hub(t,s,y)@Tr(0,-.03 if y>0 else .13,0)@R(math.pi/2,"Z")@Tr(0 if y>0 else -.10,0,0))
# 잭: 차체를 들어 올린다
for s in (1,-1):
    for y in (.13,-.13):
        for k in range(2):
            b=cyl("jk%d%d%.1f"%(s,k,y),.026-.007*k,.13,MT["steel" if k else "dark"]); 
            def jf(t,s=s,y=y,k=k):
                z=chass(t).translation.z+CORE; d=seg(t,1.75,2.05)*(1-seg(t,*JACK)); foot=max(.0,z-.13) if k==0 else (z-.13)*(1-d)+.0*d
                return Tr(s*.62*seg(t,*RAIL),y,foot)@R(-math.pi/2,"Y") if d>0 or k==0 else Tr(s*.62*seg(t,*RAIL),y,z-.13)@R(-math.pi/2,"Y")
            an(b,jf)
# ---- 타일
rnd=random.Random(3); ts=[0]*N
for i in rig.order:
    t=T[i]; ts[i]=TILE+t["g"]%2*.05+(0 if t["par"] is None else ts[t["par"]]-TILE-T[t["par"]]["g"]%2*.05+.24+rnd.random()*.09)
TE=.62; last=max(ts)+TE
print("마지막 타일 잠김",round(last,2))
def pack(g,t):
    r=next(T[i] for i in range(N) if T[i]["g"]==g and T[i]["par"] is None); nq=r["nr"].rotation_difference(V((1 if g in(0,2) else -1,0,0)))
    a=seg(t,RAIL[0]+(0 if g<2 else .55),RAIL[1]+(0 if g<2 else .75)); b=seg(t,2.0,3.0)
    start=V(((.03,-.03,.012,-.012)[g],0,CORE+.06)); s=1 if g==0 else -1; y=1 if g==2 else -1
    way=V((s*(reach(t,s)-.05),0,CORE+.10)) if g<2 else V((0,y*.62*a,CORE+.06))
    pos=(way if g<2 else start.lerp(way,1)).lerp(r["c"],b) if t>RAIL[0] else start
    if g<2: pos=start.lerp(way,seg(t,RAIL[0],RAIL[0]+.2)).lerp(r["c"],b)
    return chass(t)@M.Translation(pos)@nq.slerp(Q(),b).to_matrix().to_4x4()@M.Scale(.50+.50*seg(t,RAIL[0]+.1,2.1),4)@M.Translation(-r["c"])
TO=[]
for i in range(N):
    t=T[i]; c=t["c"]; p=[q+(c-q).normalized()*.0022 for q in t["p"]]; n=len(p); th=.007
    v=[q for q in p]+[q-t["nr"]*th for q in p]; tr=[tuple(k) for k in M_tess([p])]; tr=[k if (p[k[1]]-p[k[0]]).cross(p[k[2]]-p[k[0]]).dot(t["nr"])>0 else k[::-1] for k in tr]
    f=tr+[tuple(n+x for x in k[::-1]) for k in tr]+[(j,n+j,n+(j+1)%n,(j+1)%n) for j in range(n)]
    me=bpy.data.meshes.new(t["n"]); me.from_pydata([tuple(q) for q in v],[],f); nt_=len(tr)
    me.normals_split_custom_set([tuple(rig.smooth(t["f"],p[me.loops[l].vertex_index])) if l<3*nt_ else tuple(me.corner_normals[l].vector) for l in range(len(me.loops))]); o=obj(t["n"],me,MT[t["m"]],0); me.materials.append(MT["inner"]); TO.append(o)
    for q in range(nt_,2*nt_): me.polygons[q].material_index=1
# 앞 라이트 줄, 뒤 라이트 줄: 코 끝 타일에 붙어 함께 움직이고 마지막에 켜진다
P=rig.car.P
def strip(a,b,m,own,nm):
    a,b=V(a),V(b); d=b-a; me=bpy.data.meshes.new(nm); L=d.length; h=.011; bx=box(nm,(L,.018,h*2),m,.003); q=V((1,0,0)).rotation_difference(d); loc=M.Translation((a+b)/2+T[own]["nr"]*.004)@q.to_matrix().to_4x4(); return bx,loc,own
LS=[]
for s in (1,-1):
    f=lambda k:(P[k][0],P[k][1]*s,P[k][2])
    for a,b,m in (("N0","n1","org"),("n1","n2","org"),("T0","t1","red")):
        A,B=V(f(a)),V(f(b)); K=max(2,round((B-A).length/.22))
        for j in range(K):
            p,q=A.lerp(B,j/K),A.lerp(B,(j+1)/K); off=V((0.006 if m=="org" else -.006,0,-.03)); own=min(range(N),key=lambda i:(T[i]["c"]-(p+q)/2).length if T[i]["m"] in("light","tail") else 9); LS.append(strip(p+off,q+off,MT[m],own,"ls"))
for s_ in (1,-1):
    for k in range(3):
        y=.655+.085*k; x=2.23-.085*k-.03; ow=min((i for i in range(N) if T[i]["m"]=="light"),key=lambda i:(T[i]["c"]-V((x,y*s_,.42))).length)
        me=box("hl%d%d"%(s_,k),(.03,.055,.018),MT["wht"],.003); LS.append((me,Tr(x+.005,y*s_,.395)@R(s_*.28,"Z"),ow))
def light(t): return 9*(.0 if t<last-.25 else (1 if (t>last or int((t-last)*30)%4<2) else .1))
def apply(t):
    for o,f in ANIM: o.matrix_world=f(t)
    Wm=rig.pose(ts,TE,[pack(g,t) for g in range(4)],t)
    for o,w in zip(TO,Wm): o.matrix_world=w
    for o,l,own in LS: o.matrix_world=Wm[own]@l
def bake(t0,t1):
    fr=range(int(round((t1-t0)*FPS))+1); S.frame_start=0; S.frame_end=len(fr)-1
    objs=[o for o in S.collection.objects if o.type=="MESH" and not o.name.startswith("env")]
    for o in objs: o.rotation_mode="QUATERNION"
    prev={}
    for k in fr:
        apply(t0+k/FPS)
        for o in objs:
            q=o.rotation_quaternion.copy(); 
            if o.name in prev and prev[o.name].dot(q)<0: o.rotation_quaternion=-q; q=-q
            prev[o.name]=q; o.keyframe_insert("location",frame=k); o.keyframe_insert("rotation_quaternion",frame=k); o.keyframe_insert("scale",frame=k)
def world(sun=(43,100),st=4.5,sky=1.0):
    w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; nt=w.node_tree; tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); r=nt.nodes.new("ShaderNodeValToRGB"); e=r.color_ramp.elements
    nt.links.new(tc.outputs["Generated"],sp.inputs[0]); nt.links.new(sp.outputs[2],r.inputs[0]); nt.links.new(r.outputs[0],nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value=sky
    e[0].position=0; e[0].color=(.42,.42,.43,1); e[1].position=1; e[1].color=(.22,.42,.80,1); x=e.new(.02); x.color=(.95,.97,1,1); x=e.new(.30); x.color=(.62,.78,1,1)
    l=bpy.data.lights.new("sun","SUN"); l.energy=st; l.angle=math.radians(.6); l.color=(1,.955,.89); o=bpy.data.objects.new("sun",l); S.collection.objects.link(o); az,el=math.radians(sun[1]),math.radians(sun[0]); d=V((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))); o.rotation_euler=d.to_track_quat("Z","Y").to_euler()
def world_photo(st=4.2,sun=(43,-20),k=1.15,rot=0):
    world(sun,st,k); nt=S.world.node_tree; tx=nt.nodes.new("ShaderNodeTexEnvironment"); tx.image=bpy.data.images.load(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"env.hdr")); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,0,math.radians(rot)); tc=nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Generated"],mp.inputs[0]); nt.links.new(mp.outputs[0],tx.inputs[0]); nt.links.new(tx.outputs[0],nt.nodes["Background"].inputs[0])
def cam(p,t,lens,fstop=0,shift=(0,0)):
    c=bpy.data.cameras.new("c"); o=bpy.data.objects.new("cam",c); S.collection.objects.link(o); S.camera=o; o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat("-Z","Y").to_euler(); c.lens=lens; c.sensor_fit="VERTICAL"; c.sensor_height=36; c.shift_x,c.shift_y=shift
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(V(t)-V(p)).length
    return o
def cyc(w,h,sp,mb=True):
    S.render.engine="CYCLES"
    if os.environ.get("GPU"):
        pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
        for d_ in pr.devices: d_.use=d_.type=="OPTIX"
        S.cycles.device="GPU"; S.cycles.denoiser="OPTIX"; print("장치",[d_.name for d_ in pr.devices if d_.use])
    S.cycles.samples=sp; S.cycles.use_denoising=True; S.render.resolution_x=w; S.render.resolution_y=h; S.render.use_motion_blur=mb; S.render.motion_blur_shutter=.5; S.view_settings.view_transform="AgX"; S.cycles.max_bounces=6; S.render.use_persistent_data=True; S.cycles.use_adaptive_sampling=True

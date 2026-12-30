"""변신 순서 그림. 차 겉판은 문·보닛·앞모습처럼 큰 덩어리 그대로, 경첩 하나로만 움직인다. python board.py 폭배율 샘플 [장면들]"""
import sys; from rig2 import *
Ry=lambda a:M.Rotation(-math.radians(a),4,"Y"); Rx=lambda a:M.Rotation(math.radians(a),4,"X"); I4=M.Identity(4)
def grp(k,c):
    if k in("fender","corner","intakeL","lampL"): return "FL"
    if k in("fenderR","intakeR","lampR"): return "FR"
    if k in("nose","grille"): return "FL" if c.y>-.05 else "FR"
    if k=="hood": return "HOOD"
    if k in("glass","roof","mirrorR"): return "TOP"
    if k=="window": return "WL" if c.y>0 else "WR"
    if k in("door","mirrorL"): return "DL" if c.y>0 else "DR"
    if k in("quarter","scoop","deck","sill"): return ("SL" if c.y>0 else "SR") if k=="sill" else "QL" if c.y>0 else "QR"
CH_=[o for o in S.objects if o.type=="MESH" and o is not GR and o not in [q[0] for q in OB]]
from kit import Mesh,rotm,module
MATS=[pbr("k0",(.07,.072,.078),.9,.36),pbr("k1",(.50,.51,.52),1,.25),BRASS,pbr("k3",(.02,.02,.022),0,.5),pbr("k4",(.16,.165,.175),1,.30),pbr("k5",(.2,.21,.225),.9,.25),RUB]
def obj(nm,K):
    me=bpy.data.meshes.new(nm); me.from_pydata(np.concatenate(K.v).tolist(),[],K.f); [me.materials.append(q) for q in MATS]; me.polygons.foreach_set("material_index",K.m); o=bpy.data.objects.new(nm,me); LK(o); return o
def wheelmesh():
    K=Mesh(); K.cyl((0,0,0),.335,.25,"Y",6,56,prof=[(.235,-.5),(.315,-.5),(.335,-.36),(.335,.36),(.315,.5),(.235,.5)]); 
    for i in range(56): a=2*math.pi*i/56; K.box((.333*math.cos(a),0,.333*math.sin(a)),(.012,.20,.018),6,rotm("Y",-a),ch=.05)
    K.cyl((0,0,0),.238,.21,"Y",0,48,prof=[(.21,-.5),(.238,-.5),(.238,.5),(.21,.5)]); K.cyl((0,-.02,0),.15,.03,"Y",1,40); K.cyl((0,0,0),.05,.23,"Y",4,20)
    for sd in(-1,1):
        for i in range(10): a=2*math.pi*i/10+.12*(i%2); K.box((.13*math.cos(a),sd*.095,.13*math.sin(a)),(.21,.018,.026),4,rotm("Y",-a))
        [K.cyl((.035*math.cos(a),sd*.115,.035*math.sin(a)),.008,.02,"Y",1,6) for a in np.arange(5)*1.2566]
    return K

W0=obj("wh",wheelmesh()); WW=[]
for x_ in(1.35,-1.35):
    for s_ in(-1,1): q=bpy.data.objects.new("w",W0.data); LK(q); WW.append((x_,s_,q))
hide(W0,True); ENGK=obj("ek",module(3,.95,1.0,.42,1.3)); FRK=obj("fk",module(8,.75,.80,.26,1.2)); COR=obj("ck",module(5,.75,.42,.16,1.0))
def board(chassis,pitch,P,show,wheelphoto,handle=None,lids=True):
    """P: 덩어리별 행렬, show: 보이는 덩어리"""
    pose(chassis); B=Tr(-1.35,0,.345)@Ry(pitch)@Tr(1.35,0,-.345)
    for k,mir,a,b,c in ARM: [hide(q,True) for q in(a,b,c)]
    lidset=[FRONT,FRONT2,BACK,BACK2,*LIN,*HI,BTN]+[q for q,_ in HPL]
    for o in CH_:
        if o in lidset: hide(o,o.hide_render or not lids); continue
        o.matrix_world=B@o.matrix_world
    wz=ez(seg(chassis,*WHEEL)); g_=.30+.70*wz
    for x_,s,h,d,ty,rm,sk in HUB: [hide(q,True) for q in(h,d,ty,rm,*sk)]
    for x_,s,q in WW: r=1 if chassis>2.3 else g_; key(q,B@Tr(x_,s*(.88 if chassis>2.3 else .07+.81*ez(seg(chassis,*AXLE))),.335*r if chassis<=2.3 else .345)@M.Diagonal((r,.35+.65*r,r,1))); hide(q,chassis<1.4)
    key(ENGK,B@Tr(-1.0,0,.50)); hide(ENGK,chassis<2.4 or "TOP" in show and not pitch); key(FRK,B@Tr(1.35,0,.40)); hide(FRK,chassis<2.4); hide(ENG,True); key(COR,Tr(bc.x,bc.y,.17)@Rt(math.atan2(bw.y,bw.x),"Z")); hide(COR,not(.5<chassis<1.4))
    for o,t,mir,s in OB:
        k=t["p"]
        if PN[k].get("wheel"): key(o,I4); hide(o,not wheelphoto); o.color=(1,0,0,1); continue
        c=V(t["c"]*s); g=grp(k,c); hide(o,g not in show); m=P.get(g,I4); key(o,B@m); mv=0 if m==I4 and pitch==0 else 1; o.color=(1 if k not in("lampL","lampR") else .5,mv*.35,0,1)
    if handle is not None: hide(ho,False); key(ho,B@handle); hide(BTN,False); key(BTN,B@handle@Tr(0,0,.012))
L=lambda x,y,z:Tr(x,y,z)
front=lambda out,roll,up:{"FL":L(-.10,out,up)@about((1.9,.95,.45),Rx(-roll)@Rt(math.radians(-roll*.5),"Z")),"FR":L(-.10,-out,up)@about((1.9,-.95,.45),Rx(roll)@Rt(math.radians(roll*.5),"Z"))}
hood=lambda a:{"HOOD":about((.95,0,.86),Ry(a))}
door=lambda a:{"DL":L(0,.05*min(1,a/20),0)@about((.88,.93,.62),Ry(-a)@Rx(-a*.10)),"DR":L(0,-.05*min(1,a/20),0)@about((.88,-.93,.62),Ry(-a)@Rx(a*.10))}
top=lambda d,a:{"TOP":L(-.10*d/.5,0,-d)@about((-.55,0,.95),Ry(a))}
quar=lambda x,y,z=0:{"QL":L(x,-y,z),"QR":L(x,y,z),"SL":L(0,-y,0),"SR":L(0,y,0)}
ALLG=("FL","FR","HOOD","TOP","DL","DR","QL","QR","SL","SR")
swing=lambda a:{"FL":about((.80,.98,.45),Rt(math.radians(a),"Z")),"FR":about((.80,-.98,.45),Rt(math.radians(-a),"Z"))}
ALLG=("FL","FR","HOOD","TOP","DL","DR","QL","QR","SL","SR")
def plate(nm,X,nu,nv,emit):
    f=[(i*nu+j,i*nu+j+1,(i+1)*nu+j+1,(i+1)*nu+j) for i in range(nv-1) for j in range(nu-1)]; me=bpy.data.meshes.new(nm); me.from_pydata(X.tolist(),[],f); p,z=proj(cam,X); uv=me.uv_layers.new(); p=np.nan_to_num(p); vi=np.array([l.vertex_index for l in me.loops]); u=np.stack([(p[vi,0]+.5)/W,1-(p[vi,1]+.5)/H],1); uv.data.foreach_set("uv",np.clip(u,.002,.998).astype(np.float32).ravel()); m=bpy.data.materials.new(nm); m.use_nodes=True; n=m.node_tree; T=n.nodes.new("ShaderNodeTexImage"); T.image=bpy.data.images.load(HERE+"/BG.png"); T.extension="EXTEND"
    if emit: e=n.nodes.new("ShaderNodeEmission"); n.links.new(T.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],n.nodes["Material Output"].inputs[0])
    else: b=n.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value=.85; b.inputs["Specular IOR Level"].default_value=.15; hs=n.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Value"].default_value=1.16; n.links.new(T.outputs[0],hs.inputs["Color"]); n.links.new(hs.outputs[0],b.inputs["Base Color"])
    me.materials.append(m); o=bpy.data.objects.new(nm,me); LK(o); return o
cw=V(cam[1:4]); fh=V((F.x,F.y,0)).normalized(); rh=V((fh.y,-fh.x,0)); D0=20.5
gu,gv=np.meshgrid(np.linspace(-16,16,161),np.concatenate([np.linspace(1.2,12,120),np.linspace(12.2,D0,40)])); GX=np.array(cw)[None]*[1,1,0]+gu.reshape(-1,1)*np.array(rh)+gv.reshape(-1,1)*np.array(fh); PG=plate("pg",GX,161,160,False)
wu,wz=np.meshgrid(np.linspace(-26,26,120),np.linspace(0,26,80)); WX=np.array(cw)[None]*[1,1,0]+wu.reshape(-1,1)*np.array(rh)+np.array(fh)*D0+np.stack([0*wz.ravel(),0*wz.ravel(),wz.ravel()],1); PW=plate("pw",WX,120,80,True)
mi=bpy.data.images.load(HERE+"/man.png"); mw,mh=mi.size; me=bpy.data.meshes.new("man"); hh=1.80; ww=hh*mw/mh; me.from_pydata([(-ww/2,0,0),(ww/2,0,0),(ww/2,0,hh),(-ww/2,0,hh)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],"uv",q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; mm=bpy.data.materials.new("man"); mm.use_nodes=True; n=mm.node_tree; T=n.nodes.new("ShaderNodeTexImage"); T.image=mi; e=n.nodes.new("ShaderNodeEmission"); tr=n.nodes.new("ShaderNodeBsdfTransparent"); mx=n.nodes.new("ShaderNodeMixShader"); n.links.new(T.outputs[0],e.inputs[0]); n.links.new(T.outputs[1],mx.inputs[0]); n.links.new(tr.outputs[0],mx.inputs[1]); n.links.new(e.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],n.nodes["Material Output"].inputs[0]); me.materials.append(mm); MAN=bpy.data.objects.new("man",me); LK(MAN)
S.render.film_transparent=False
PHOTO=co.matrix_world.copy(); PL=cd.lens
def look(p,q,roll=0):
    f_=(V(q)-V(p)).normalized(); r_=f_.cross(V((0,0,1))).normalized(); u_=r_.cross(f_); return M(((r_.x,u_.x,-f_.x,p[0]),(r_.y,u_.y,-f_.y,p[1]),(r_.z,u_.z,-f_.z,p[2]),(0,0,0,1)))@Rt(math.radians(roll),"Z")

RNG=np.random.default_rng(5); FILL=[]
KITS=[obj(f"kit{i}",module(10+i,.62,.62,.40,1.25)) for i in range(6)]; [hide(o,True) for o in KITS]
for x in np.arange(-1.7,2.0,.46):
    for y in(-.36,0,.36):
        if abs(x-1.35)<.3 and abs(y)>.3: continue
        o=bpy.data.objects.new("fill",KITS[int(RNG.integers(6))].data); LK(o); d=(.50,.40,.34 if x<-.5 or x>.8 else .20); key(o,Tr(x,y,.36+(.10 if x<-.5 else 0))@M.Diagonal((RNG.choice([-1,1])*d[0]/.62,d[1]/.62,d[2]/.40,1))); FILL.append((o,x))
GL=[]
def glow(p,e,c=(1,.86,.62),r=.05):
    l=bpy.data.lights.new("gl","POINT"); l.energy=e; l.color=c; l.shadow_soft_size=r; o=bpy.data.objects.new("gl",l); o.location=p; LK(o); o.visible_glossy=False; GL.append(o)
LED=pbr("led",(1,1,1),0,.5,em=14,ec=(.80,.90,1))
def lamp(p,s): o=box("led",s,LED,0); o.location=p; GL.append(o)
A8=ALLG
# 장면: chassis,겉판행렬,보이는판,바퀴사진, 카메라(위치,보는곳,렌즈,기울기), 사람(위치,크기), 채움, 불빛
WIDE=((8.3,3.65,.62),(.5,.36,.80),29,0); MP=(1.15,1.72)
ALLW=(*ALLG,"WL","WR")
def tele(f,r,y,z,seam=0):
    """차 전체를 망원경처럼 접는다. f 앞을 뒤로, r 뒤를 앞으로, y 옆을 안으로, z 지붕을 아래로. 음수면 벌어진 틈"""
    P={"FL":L(-f,-y,-z*.25),"FR":L(-f,y,-z*.25),"HOOD":L(-f*.72,0,-z*.45),"TOP":L(0,0,-z),"DL":L(0,-y*1.12,-z*.3),"DR":L(0,y*1.12,-z*.3),"QL":L(r,-y,-z*.4),"QR":L(r,y,-z*.4),"SL":L(0,-y,0),"SR":L(0,y,0)}
    P["WL"]=L(0,-y*1.1,-z*.8); P["WR"]=L(0,y*1.1,-z*.8); return P
LM=pbr("liner",(.045,.047,.052),.9,.38); LIN2=[]
for o,t,mir,s_ in OB:
    if PN[t["p"]].get("wheel") or "mirror" in t["p"]: continue
    me=o.data.copy(); me.materials.clear(); me.materials.append(LM); q=bpy.data.objects.new("ln",me); LK(q); hide(q,True); LIN2.append((q,grp(t["p"],V(t["c"]*s_))))
CC=V((0,0,.45))
def liner(P,show):
    for q,g in LIN2:
        hide(q,not show); m=P.get(g,I4); d=m.translation*.0; tr=m.to_translation() if g not in() else d; key(q,Tr(tr*(1 if tr.length>.15 else .55))@about(CC,M.Diagonal((.965,.94,.93,1))))

# 속몸: 차 모양을 빈틈없이 채운 금속 갈비
nt=LM.node_tree; bs=nt.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value=(.30,.31,.33,1); bs.inputs["Metallic"].default_value=1
tc_=nt.nodes.new("ShaderNodeTexCoord"); gm=nt.nodes.new("ShaderNodeNewGeometry"); bmp=None
def wave(scale,dirn,rng):
    w_=nt.nodes.new("ShaderNodeTexWave"); w_.bands_direction=dirn; w_.inputs["Scale"].default_value=scale; w_.inputs["Distortion"].default_value=.0; nt.links.new(gm.outputs["Position"],w_.inputs[0]); r_=nt.nodes.new("ShaderNodeValToRGB"); r_.color_ramp.elements[0].position=rng[0]; r_.color_ramp.elements[1].position=rng[1]; nt.links.new(w_.outputs["Color"],r_.inputs[0]); return r_
r1=wave(5.2,"X",(.05,.22)); r2=wave(.95,"Z",(.004,.02)); mu=nt.nodes.new("ShaderNodeMath"); mu.operation="MULTIPLY"; nt.links.new(r1.outputs[0],mu.inputs[0]); nt.links.new(r2.outputs[0],mu.inputs[1])
bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=1; bp.inputs["Distance"].default_value=.02; nt.links.new(mu.outputs[0],bp.inputs["Height"]); nt.links.new(bp.outputs[0],bs.inputs["Normal"])
cr_=nt.nodes.new("ShaderNodeValToRGB"); cr_.color_ramp.elements[0].color=(.03,.031,.034,1); cr_.color_ramp.elements[1].color=(.17,.175,.185,1); nt.links.new(mu.outputs[0],cr_.inputs[0]); nt.links.new(cr_.outputs[0],bs.inputs["Base Color"])
# 캐리어 0.52 x 0.30 x 0.78
CW,CD,CHH=.52,.30,.78; SHELL=pbr("shell",(.075,.08,.088),.75,.34); 
def objm(nm,K,ms): o=obj(nm,K); o.data.materials.clear(); [o.data.materials.append(m_) for m_ in ms]; return o
CM=[SHELL,MATS[1],MATS[2],MATS[3],MATS[4],SHELL,RUB]
def half(sd):
    """누운 캐리어 반쪽. 원점은 갈라지는 면의 가운데, z가 바깥쪽"""
    K=Mesh(); K.box((0,0,.07),(CHH,CW,.14),0,ch=.35)
    for y in np.linspace(-.20,.20,9): K.box((0,y,.142),(CHH*.90,.022,.014),0,ch=.4)
    K.box((0,0,.004),(CHH+.006,CW+.006,.012),1)
    for x in(-1,1):
        for y in(-1,1): K.box((x*(CHH/2-.03),y*(CW/2-.03),.075),(.075,.075,.150),4,ch=.35)
    return K
HA=objm("ha",half(1),CM); HB2=objm("hb",half(-1),CM)
K=Mesh(); 
for x in(-1,1):
    for y in(-1,1): K.cyl((y*.0+ (CHH/2+.035),y*(CW/2-.06),x*.09),.032,.026,"Y",6,20); K.box((CHH/2+.012,y*(CW/2-.06),x*.09),(.03,.05,.05),4)
CWH=objm("cwh",K,CM); K=Mesh(); [K.cyl((-CHH/2-.24,y*.12,.0),.009,.50,"X",1,12) for y in(-1,1)]; K.box((-CHH/2-.49,0,0),(.035,.30,.032),0,ch=.4); CHD=objm("chd",K,CM)
K=Mesh(); K.cyl((0,0,0),.045,.012,"Z",1,32); CBT=objm("cbt",K,CM); CBL=box("cbl",(.05,.05,.014),LED,0)
FANK=Mesh()
for a in np.linspace(-.52,.52,8):
    for y in(-.18,-.06,.06,.18): d_=(math.sin(a),math.cos(a)); FANK.box((d_[0]*.27,y+a*.015,d_[1]*.27),(.022,.085,.50),1 if int(round(y*100))%4 else 4,rotm("Y",a),ch=.3)
FANK.cyl((0,0,.03),.09,.46,"Y",0,28); [FANK.gear((0,y,.05),.12,.02,"Y",2 if abs(y)<.1 else 4,20) for y in(-.21,-.07,.07,.21)]
FAN=obj("fan",FANK); INN=[]
for sd,h_ in((1,HA),(-1,HB2)):
    K=module(31+sd,CHH*.86,CW*.84,.16,1.4); q=obj("inn",K); INN.append(q)
CAR_=[*INN,HA,HB2,CWH,CHD,CBT,CBL,FAN]; [hide(z,True) for z in CAR_]
def carrier(mode,at=(0,0),yaw=0):
    G=Tr(at[0],at[1],0)@Rt(math.radians(yaw),"Z"); [hide(z,z is FAN or z in INN) for z in CAR_]
    if mode=="up": A=G@Tr(0,0,CHH/2+.07)@Rt(math.pi/2,"Y"); key(HA,A); key(HB2,A@Rt(math.pi,"X")); key(CWH,A); key(CHD,A); key(CBT,A@Tr(-.22,0,.150)); key(CBL,A@Tr(-.22,0,.150))
    if mode=="flat": A=G@Tr(0,0,.157); key(HA,A@Tr(0,0,.012)); key(HB2,A@Rt(math.pi,"X")); key(CWH,A); key(CHD,A@Tr(.46,0,0)); key(CBT,A@Tr(-.22,0,.163)); key(CBL,A@Tr(-.22,0,.163))
    if mode=="open":
        hide(FAN,False); key(FAN,G@Tr(0,0,.12)); [hide(z,True) for z in(CWH,CHD,CBT,CBL)]
        key(HA,G@Tr(.20,0,.40)@Rt(math.radians(72),"Y")); key(HB2,G@Tr(-.20,0,.40)@Rt(math.radians(-72),"Y")); [hide(z,False) for z in INN]; [key(INN[k_],G@Tr(sg*.20,0,.40)@Rt(math.radians(sg*72),"Y")@Tr(0,0,-.05)) for k_,sg in((0,1),(1,-1))]
def cascade(x0,w=.42):
    """겉판이 뒤에서 앞으로 비늘처럼 덮인다. x0 앞쪽은 아직 속몸"""
    for o,t,mir,s_ in OB:
        if PN[t["p"]].get("wheel"): hide(o,False); key(o,I4); continue
        c=V(t["c"]*s_); n=V(PN[t["p"]]["n"]*s_); d=(c.x-x0)/w; hide(o,bool(d>1))
        if 0<d<=1: e=d; ax=n.cross(V((1,0,0))).normalized(); key(o,Tr(n*(.015+.035*e)+V((-.16*e,0,0)))@about(c-V((.12,0,0)),M.Rotation(-math.radians(20*e),4,ax)))
        else: key(o,I4)
SEAT=[*STS,*STB,DSH]; 
import time
from mathutils.bvhtree import BVHTree
DUR=10.5; NF=315      # 10.5초 x 30장. 편집에서 속도를 바꾸지 않는다
def lerp(a,b,u): return a+(b-a)*u
def kf(t,K):
    if t<=K[0][0]: return K[0][1]
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); m=b[2] if len(b)>2 else "s"; u={"s":ez(u),"in":u**2.6,"out":1-(1-u)**3,"l":u,"b":1+2.4*(u-1)**3+1.4*(u-1)**2}[m]; A,B_=a[1],b[1]
            return tuple(lerp(p,q,u) for p,q in zip(A,B_)) if isinstance(A,tuple) else lerp(A,B_,u)
    return K[-1][1]
# ---------- 속몸: 차 겉모양을 재서 갈비 고리와 금속 판으로 짠다 ----------
vs,fs=[],[]
for o,t,mir,s_ in OB:
    if PN[t["p"]].get("wheel") or "mirror" in t["p"]: continue
    n0=len(vs); vs+=[v.co.copy() for v in o.data.vertices]; fs+=[tuple(i+n0 for i in p.vertices) for p in o.data.polygons]
BV=BVHTree.FromPolygons(vs,fs); XS=np.arange(-2.12,2.20,.150); NA=15; AN=np.radians(np.linspace(-14,194,NA+1)); ZC=.44
R=np.full((len(XS),NA*2+1),np.nan)
for i,x in enumerate(XS):
    for j,a in enumerate(np.linspace(AN[0],AN[-1],NA*2+1)):
        d=V((0,math.cos(a),math.sin(a))); h=BV.ray_cast(V((float(x),0,ZC))+d*2.6,-d,2.5)
        if h[0] is not None: R[i,j]=2.6-h[3]
R=np.fmax(R,R[:,::-1]); 
for i in range(len(XS)):
    ok=~np.isnan(R[i]); R[i]=np.interp(np.arange(R.shape[1]),np.where(ok)[0],R[i][ok]) if ok.sum()>3 else np.nan
g_=~np.isnan(R[:,0]); R=np.stack([np.interp(XS,XS[g_],R[g_,j]) for j in range(R.shape[1])],1)
_f=os.path.join(HERE,"body_R.npy")
if os.path.exists(_f): R=np.load(_f)
else:
    from scipy.ndimage import median_filter,gaussian_filter
    R=gaussian_filter(median_filter(R,(3,3),mode="nearest"),(.6,.5),mode="nearest")*.955-.012; np.save(_f,R)
STEEL=[pbr("s0",(.36,.37,.39),1,.26),pbr("s1",(.13,.135,.145),1,.34),pbr("s2",(.045,.047,.052),.9,.4),BRASS]
GR_=np.random.default_rng(11); PLATES=[]; HOOPS=[]; NPART=0
def P_(i,a,k=1.0): r=float(np.interp(a,np.linspace(AN[0],AN[-1],NA*2+1),R[i]))*k; return V((float(XS[i]),r*math.cos(a),ZC+r*math.sin(a)))
def mesh2(nm,K):
    global NPART; NPART+=K.parts; me=bpy.data.meshes.new(nm); me.from_pydata(np.concatenate(K.v).tolist(),[],K.f); [me.materials.append(q) for q in STEEL]; me.polygons.foreach_set("material_index",K.m); o=bpy.data.objects.new(nm,me); LK(o); return o
def arch(p): return any(math.hypot(p.x-x_,p.z-.345)<.40 and abs(p.y)>.55 for x_ in(1.35,-1.35))
for i,x in enumerate(XS):
    K=Mesh(); pts=[P_(i,a,.90)-V((float(x),0,ZC)) for a in np.linspace(AN[0],AN[-1],19)]
    for a,b in zip(pts,pts[1:]):
        if arch((a+b)/2+V((float(x),0,ZC))): continue
        K.pipe([tuple(a),tuple((a+b)/2),tuple(b)],.016,1,6,2)
    if K.n: HOOPS.append((mesh2("hoop",K),i))
    for j in range(NA):
        a0,a1=AN[j],AN[j+1]; A,B_=P_(i,a0),P_(i,a1); c=(A+B_)/2
        if arch(c): continue
        T=(B_-A).normalized(); nx=P_(min(i+1,len(XS)-1),(a0+a1)/2)-P_(max(i-1,0),(a0+a1)/2); X_=nx.normalized(); N_=X_.cross(T).normalized(); N_=N_ if N_.dot(c-V((c.x,0,ZC)))>0 else -N_; T=N_.cross(X_).normalized()
        w,l=(B_-A).length*.93,.185*max(1,nx.length/.30); K=Mesh(); m0=int(GR_.choice([0,0,1,1,1,2]))
        K.box((0,0,0),(l,w,.022),m0,ch=.35); K.box((-l*.12,0,.013),(l*.55,w*.60,.014),int(GR_.choice([1,2])),ch=.4)
        for q in(-1,1): K.cyl((l*.36,q*w*.33,.014),.010,.012,"Z",3 if GR_.random()<.25 else 0,8); K.box((0,q*w*.44,.012),(l*.7,.010,.016),0,ch=.3)
        for q in range(4): K.box((-l*.32+q*l*.13,0,.022),(.008,w*.46,.010),0,ch=.3)
        K.cyl((-l*.46,0,-.004),.014,w*.92,"Y",1,10)
        if GR_.random()<.4: K.cyl((0,w*.22,.024),.009,l*.8,"X",0,10); K.cyl((-l*.2,w*.22,.024),.014,l*.35,"X",2,10)
        if GR_.random()<.22: K.gear((l*.05,-w*.16,.03),min(.05,w*.25),.018,"Y",3,12)
        o=mesh2("pl",K); m=M(((X_.x,T.x,N_.x,c.x),(X_.y,T.y,N_.y,c.y),(X_.z,T.z,N_.z,c.z),(0,0,0,1))); PLATES.append((o,i,j,m,l))
CAPS=[]
for x,r_ in((1.93,.62),(-1.95,.66)): K=module(77+int(x),.34,r_*2,.36,1.6); CAPS.append((obj("cap",K),x))
# 앞면: 범퍼 자리를 재서 가지런한 판으로 덮는다(부서진 차처럼 보이지 않게)
NOSE=[]; GN_=np.random.default_rng(5); YS_=np.linspace(-.80,.80,10); XF=[]
for y in YS_:
    h_=[BV.ray_cast(V((3.2,float(y),float(z))),V((-1,0,0)),2.2)[0] for z in np.linspace(.24,.60,9)]; h_=[q.x for q in h_ if q is not None]; XF.append(np.percentile(h_,35) if len(h_)>2 else np.nan)
XF=np.array(XF); XF=np.fmin(XF,XF[::-1]) if np.isfinite(XF).any() else XF; g_=np.isfinite(XF); XF=np.polyval(np.polyfit(YS_[g_]**2,XF[g_],2),YS_**2)-.055; print("앞면 x",np.round(XF,2))
for a in range(9):
    for b in range(4):
        A,B_=V((XF[a],YS_[a],0)),V((XF[a+1],YS_[a+1],0)); T=(B_-A).normalized(); N_=T.cross(V((0,0,1))).normalized(); c=(A+B_)/2; z=.205+b*.118; c=V((c.x-(.05 if b==3 else 0),c.y,z)); w=(B_-A).length*.94; h=.112; K=Mesh(); m0=int(GN_.choice([0,1,1,2]))
        K.box((0,0,0),(w,h,.022),m0,ch=.35); K.box((0,0,.013),(w*.62,h*.6,.014),int(GN_.choice([1,2])),ch=.4)
        for q in(-1,1): K.cyl((q*w*.40,h*.30,.014),.008,.012,"Z",3 if GN_.random()<.3 else 0,8); K.box((0,q*h*.43,.012),(w*.7,.008,.016),0,ch=.3)
        for q in range(4): K.box((-w*.21+q*w*.14,0,.022),(.008,h*.46,.010),0,ch=.3)
        o=mesh2("ns",K); Z_=V((0,0,1)); NOSE.append((o,M(((T.x,Z_.x,N_.x,c.x),(T.y,Z_.y,N_.y,c.y),(T.z,Z_.z,N_.z,c.z),(0,0,0,1))),a,b,h))
print("속몸 부품",NPART,"판",len(PLATES),flush=True)
# ---------- 부채 날 ----------
BLD=[]
for k,a in enumerate(np.linspace(-1.0,1.0,13)):
    K=Mesh()
    for y in(-.19,-.115,-.04,.04,.115,.19): K.box((0,y,.27),(.020,.055,.46),int(abs(y*100)//4%2),ch=.3); K.box((.013,y,.36),(.012,.03,.22),2,ch=.3); K.cyl((0,y,.50),.012,.05,"Y",3,10)
    BLD.append((mesh2("bl",K),a))
K=Mesh(); K.cyl((0,0,0),.075,.46,"Y",2,28); [K.gear((0,y,0),.12,.02,"Y",0 if abs(y)<.1 else 3,20) for y in(-.21,-.07,.07,.21)]; HUBF=mesh2("hubf",K)
# ---------- 불꽃: 판이 맞물리는 자리에서 튄다 ----------
SPK=pbr("spk",(1,.5,.15),0,.5,em=30,ec=(1,.52,.16)); SP_=[]; K=Mesh(); K.box((0,0,0),(1,.12,.12),0); me=bpy.data.meshes.new("spk"); me.from_pydata(np.concatenate(K.v).tolist(),[],K.f); me.materials.append(SPK)
def burst(t0,p,n,v,seed):
    g=np.random.default_rng(seed)
    for _ in range(n): o=bpy.data.objects.new("spk",me); LK(o); d=g.normal(0,1,3); d[2]=abs(d[2])*.9+.2; SP_.append((o,t0+float(g.uniform(0,.04)),V(p)+V((0,float(g.uniform(-.2,.2)),0)),V((d/np.linalg.norm(d)*v*g.uniform(.4,1)).tolist()),float(g.uniform(.15,.38))))
C0=V((.30,0,0)); YAW=70
# ---------- 캐리어: 무광 카본 + 브러시드 티타늄 ----------
def carbon(nm,c=(.022,.023,.026),sc=70):
    m=pbr(nm,c,.35,.46); n=m.node_tree; b=n.nodes["Principled BSDF"]; tc=n.nodes.new("ShaderNodeTexCoord"); ck=n.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value=sc; n.links.new(tc.outputs["Object"],ck.inputs[0]); mx=n.nodes.new("ShaderNodeMapRange"); mx.inputs["To Min"].default_value=.30; mx.inputs["To Max"].default_value=.55; n.links.new(ck.outputs[1],mx.inputs[0]); n.links.new(mx.outputs[0],b.inputs["Roughness"]); rp=n.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color=(c[0]*.8,c[1]*.8,c[2]*.8,1); rp.color_ramp.elements[1].color=(c[0]*1.35,c[1]*1.35,c[2]*1.4,1); n.links.new(ck.outputs[1],rp.inputs[0]); n.links.new(rp.outputs[0],b.inputs["Base Color"]); return m
CARB=carbon("carb",(.030,.031,.034),190); TITAN=pbr("titan",(.21,.21,.215),1,.24); COPPER=pbr("copper",(.62,.27,.12),1,.28)
def neon(nm,c): m=pbr(nm,(1,1,1),0,.5,em=1,ec=c); return m,m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
CYAN,cyS=neon("cy",(.10,.75,1)); ORNG,orS=neon("og",(1,.36,.06)); REDL,rdS=neon("rd",(1,.02,.02)); WAVE,wvS=neon("wv",(.15,.80,1))
def mm(nm,K,ms):
    me=bpy.data.meshes.new(nm); me.from_pydata(np.concatenate(K.v).tolist(),[],K.f); [me.materials.append(q) for q in ms]; me.polygons.foreach_set("material_index",K.m); o=bpy.data.objects.new(nm,me); LK(o); return o
CNR=pbr("cnr",(.05,.05,.05),1,.3); PST=pbr("pst",(.4,.4,.4),1,.15); CMS=[CARB,TITAN,BRASS,COPPER,STEEL[1],CYAN,RUB,CNR,PST]
for z in(HA,HB2,CWH,CHD,CBT,CBL,FAN): hide(z,True)
def shell():
    K=Mesh(); K.box((0,0,.075),(CHH-.05,CW-.05,.13),0,ch=.30); K.box((0,0,.075),(CHH-.16,CW,.10),0,ch=.3); K.box((0,0,.075),(CHH,CW-.16,.10),0,ch=.3)
    for y in(-.17,-.085,0,.085,.17): K.box((0,y,.141),(CHH*.80,.034,.012),0,ch=.4)
    K.box((0,0,.004),(CHH-.06,CW-.06,.010),1); return K
SH_=[mm("sh",shell(),CMS) for _ in(0,1)]
COR8=[]
for h in(0,1):
    for x in(-1,1):
        for y in(-1,1):
            K=Mesh(); K.rbox((0,0,0),(.074,.074,.150),7,k=.017,n=6)
            for z_ in(-.022,.022): K.cyl((x*.0375,0,z_),.0072,.0035,"X",8,6); K.cyl((0,y*.0375,z_),.0072,.0035,"Y",8,6)          # 볼트
            for z_ in(-.035,.035): K.cyl((-x*.10,0,z_),.0075,.13,"X",8,20); K.cyl((0,-y*.10,z_),.0075,.13,"Y",8,20)          # 밀려 나오는 유압 막대
            K.cyl((-x*.055,-y*.055,.0),.013,.10,"X",4,24); COR8.append((mm("cr",K,CMS),h,x,y))
NEO=[]
for h in(0,1):
    K=Mesh(); 
    for y in(-1,1): K.box((0,y*(CW/2-.004),.006),(CHH*.78,.012,.010),5)
    for x in(-1,1): K.box((x*(CHH/2-.004),0,.006),(.012,CW*.66,.010),5)
    for y in(-.128,.128): K.box((0,y,.144),(CHH*.62,.0042,.006),5)
    NEO.append(mm("neo",K,CMS))
K=Mesh(); [K.cyl((-CHH/2-.24,y*.12,.0),.010,.50,"X",1,14) for y in(-1,1)]; K.box((-CHH/2-.49,0,0),(.042,.30,.040),0,ch=.4); K.box((-CHH/2-.512,0,0),(.006,.07,.026),4); HND=mm("hnd",K,CMS); K=Mesh(); K.box((-CHH/2-.516,0,0),(.004,.052,.018),0); PAD=mm("pad",K,[CYAN])
K=Mesh(); 
for y in(-1,1):
    for z in(-1,1): K.cyl((CHH/2+.035,y*(CW/2-.07),z*.09),.034,.028,"Y",6,20); K.box((CHH/2+.010,y*(CW/2-.07),z*.09),(.035,.05,.05),1)
CWL=mm("cwl",K,CMS)
# 속 부품: 구리 코일, 냉각관, 유압 실린더를 더 채운 두 덩어리
for q in INN: hide(q,True)
IN2=[]
for h in(0,1):
    K=module(131+h,CHH*.74,CW*.68,.15,1.9); K.m=[{0:4,1:1,2:2,3:4,4:4,5:4,6:4}.get(q,4) for q in K.m]
    for i in range(9): K.cyl((-.26+i*.026,.13,.10),.034,.013,"X",3,14)
    for y in(-.15,-.05,.05): K.pipe([(-.30,y,.09),(-.1,y+.04,.125),(.12,y-.03,.12),(.30,y+.02,.09)],.011,3,8,4)
    for y in(-.18,.02): K.cyl((.13,y,.12),.024,.26,"X",4,14); K.cyl((.30,y,.12),.012,.14,"X",1,12)
    IN2.append(mm("in2",K,CMS))
# 바퀴 안쪽 시안 고리, 관절 주황 점
WG=[]
for x_,s_,w_ in WW:
    K=Mesh(); n_=28
    for i in range(n_): a=2*math.pi*i/n_; K.box((.225*math.cos(a),0,.225*math.sin(a)),(.012,.200,.052),0,rotm("Y",-a),ch=.2)
    WG.append((mm("wg",K,[CYAN]),w_))
JD=[]
for o,i,j,m,l_ in PLATES:
    if (i*3+j)%5: continue
    K=Mesh(); K.cyl((-l_*.46,0,.010),.010,.07,"Y",0,8); JD.append((mm("jd",K,[ORNG]),o))
# 공력 부품: 스플리터, 리어 윙, 디퓨저
K=Mesh(); K.box((0,0,0),(.16,1.20,.018),0,ch=.4); [K.box((-.02,y,.015),(.12,.012,.02),1) for y in(-.5,-.17,.17,.5)]; SPL=mm("spl",K,CMS)
K=Mesh(); K.box((0,0,0),(.30,1.66,.030),0,rotm("Y",-.10),ch=.45); [K.box((-.02,y*.83,-.02),(.34,.016,.15),0,ch=.4) for y in(-1,1)]; [K.box((.05,y*.42,-.13),(.09,.022,.26),1,rotm("Y",.25),ch=.4) for y in(-1,1)]; WING=mm("wing",K,CMS)
K=Mesh(); K.box((0,0,0),(.40,1.35,.024),0,rotm("Y",.20),ch=.4); [K.box((-.02,y,-.045),(.42,.014,.11),1 if abs(y)<.1 else 0,rotm("Y",.20),ch=.4) for y in np.linspace(-.60,.60,9)]; DIF=mm("dif",K,CMS)
K=Mesh(); K.box((0,0,0),(.10,1.62,.30),0,ch=.3); [K.box((-.052,0,z),(.012,1.30,.012),1) for z in(-.10,-.06,-.02)]; [K.box((-.056,y*.56,.075),(.014,.40,.075),4,ch=.3) for y in(-1,1)]; RFA=mm("rfa",K,CMS)
K=Mesh()
for y in(-1,1):
    K.box((-.066,y*.56,.090),(.010,.36,.016),0); K.box((-.066,y*.56,.058),(.010,.30,.010),0); [K.box((-.066,y*(.42+.12*q),.075),(.010,.012,.050),0) for q in range(3)]
RLA=mm("rla",K,[REDL])
PNT=pbr("pnt",(.040,.043,.048),.85,.24); BODY=[]
rx=np.linspace(XS[0]-.02,-.66,24); NB=44; av=np.linspace(AN[0],AN[-1],NB); RR=np.stack([np.interp(rx,XS,np.array([np.interp(a,np.linspace(AN[0],AN[-1],NA*2+1),R[i]) for i in range(len(XS))])) for a in av]  ,1)*.990
v_=[]; f_=[]
for i,x in enumerate(rx):
    zt=float((ZC+RR[i]*np.sin(av)).max()); zm=float(np.interp(x,[-2.14,-1.6,-1.1,-.66],[.83,.94,1.02,1.07])); q_=min(1,(zm-.60)/(zt-.60))
    for j,a in enumerate(av): z=float(ZC+RR[i,j]*math.sin(a)); v_.append((float(x),float(RR[i,j]*math.cos(a)),.60+(z-.60)*q_ if z>.60 else z))
for i in range(len(rx)-1):
    for j in range(NB-1):
        p=V(v_[i*NB+j]); 
        if math.hypot(p.x+1.35,p.z-.345)<.375 and abs(p.y)>.5: continue
        f_.append((i*NB+j,i*NB+j+1,(i+1)*NB+j+1,(i+1)*NB+j))
f_.append(tuple(range(NB))); v_=v_; me=bpy.data.meshes.new("body"); me.from_pydata(v_,[],f_); me.materials.append(PNT); me.polygons.foreach_set("use_smooth",[len(p.vertices)==4 for p in me.polygons]); BDY=bpy.data.objects.new("body",me); LK(BDY)
K=Mesh()
for x in np.linspace(-1.78,-1.02,7): zz=float(np.interp(x,XS,R[:,NA])); K.box((float(x),0,ZC+zz*1.012-.004),(.075,.86-.10*abs(x+1.2),.014),0,rotm("Y",.22),ch=.3)
LOU=mm("lou",K,CMS)
# 실내와 좌석
LEA=pbr("lea",(.030,.029,.029),0,.55); K=Mesh(); K.box((.25,0,.20),(1.9,1.50,.04),0); K.box((-.62,0,.55),(.05,1.45,.75),0); K.box((.98,0,.52),(.26,1.40,.36),0,ch=.3); K.box((.15,-.78,.48),(1.5,.03,.56),0); K.box((.1,0,.30),(1.3,.20,.18),0,ch=.3); K.cyl((.72,.36,.66),.17,.025,"X",1,28,prof=[(.13,-.5),(.17,-.5),(.17,.5),(.13,.5)]); TUB=mm("tub",K,[LEA,STEEL[1]])
def seat():
    K=Mesh(); K.box((0,0,.10),(.50,.46,.14),0,ch=.4); [K.box((.02,y*.215,.17),(.46,.09,.12),0,ch=.5) for y in(-1,1)]; R1=rotm("Y",-.32); K.box((-.29,0,.44),(.13,.42,.62),0,R1,ch=.4); [K.box((-.23,y*.20,.42),(.17,.09,.50),0,R1,ch=.5) for y in(-1,1)]; K.box((-.40,0,.80),(.10,.25,.17),0,R1,ch=.4)
    [K.box((-.185,y*.09,.42),(.012,.012,.48),1,R1) for y in(-1,1)]; [K.box((.02,y*.09,.176),(.40,.012,.008),1) for y in(-1,1)]; return K
SEA=[mm("sea",seat(),[LEA,ORNG]) for _ in(0,1)]
# 유리가 생길 때 스치는 에너지 격자
EH=[]
for i,x in enumerate(np.arange(-1.10,1.45,.085)):
    ii=int(np.clip(round((x-XS[0])/.15),0,len(XS)-1)); K=Mesh(); an=np.linspace(math.radians(38),math.radians(142),22); pt=[P_(ii,a,1.085)-V((float(XS[ii]),0,0)) for a in an]; [K.pipe([tuple(p),tuple((p+q)/2),tuple(q)],.0045,0,5,2) for p,q in zip(pt,pt[1:])]
    for p in pt[::3]: K.box(tuple(p),(.085,.006,.006),0)
    o=mm("eh",K,[WAVE]); key(o,Tr(float(x),0,0)); EH.append((o,float(x)))
# 증기와 먼지: 부드러운 연기 그림을 카메라 쪽으로 세워 띄운다
def smoke(k):
    f=os.path.join(HERE,f"smk{k}.png")
    if not os.path.exists(f):
        g=np.random.default_rng(k); n=256; a=np.zeros((n,n)); 
        for o_ in range(6): q=2**(o_+2); a+=cv2.resize(g.normal(0,1,(q,q)),(n,n),interpolation=cv2.INTER_CUBIC)/2**(o_*.8)
        y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; r=np.sqrt(x*x+y*y); al=np.clip(1.05-r*1.25+a*.17,0,1)**1.5*np.clip((1-r)*4,0,1); sh_=np.clip(.80+a*.07-y*-.10,0,1); im=np.dstack([sh_*255]*3+[al*255]).astype(np.uint8); cv2.imwrite(f,im)
    return bpy.data.images.load(f)
SMM=[]
for k in range(4):
    m=bpy.data.materials.new(f"sm{k}"); m.use_nodes=True; n=m.node_tree; T=n.nodes.new("ShaderNodeTexImage"); T.image=smoke(k); oi=n.nodes.new("ShaderNodeObjectInfo"); e=n.nodes.new("ShaderNodeEmission"); mu_=n.nodes.new("ShaderNodeMix"); mu_.data_type="RGBA"; mu_.blend_type="MULTIPLY"; mu_.inputs[0].default_value=1; n.links.new(T.outputs[0],mu_.inputs[6]); n.links.new(oi.outputs["Color"],mu_.inputs[7]); n.links.new(mu_.outputs[2],e.inputs[0]); tr=n.nodes.new("ShaderNodeBsdfTransparent"); mx=n.nodes.new("ShaderNodeMixShader"); ml=n.nodes.new("ShaderNodeMath"); ml.operation="MULTIPLY"; n.links.new(T.outputs[1],ml.inputs[0]); n.links.new(oi.outputs["Alpha"],ml.inputs[1]); n.links.new(ml.outputs[0],mx.inputs[0]); n.links.new(tr.outputs[0],mx.inputs[1]); n.links.new(e.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],n.nodes["Material Output"].inputs[0]); SMM.append(m)
PUF=[]
def puff(t0,p,v,s0,s1,life,al,col,seed):
    k=seed%4; me=bpy.data.meshes.new("pf"); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],"uv",q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(SMM[k]); o=bpy.data.objects.new("pf",me); LK(o); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; PUF.append((o,t0,V(p),V(v),s0,s1,life,al,col,seed))
gp=np.random.default_rng(9); GY=Rt(math.radians(YAW),"Z"); T_ST=1.62; T_LAND=3.30; T_SNAP=5.72
for k in range(30):
    a=float(gp.uniform(0,6.28)); z=float(gp.uniform(.10,.85)); d=V((math.cos(a),math.sin(a),float(gp.uniform(-.1,.35)))); puff(T_ST+float(gp.uniform(0,.34)),C0+V((d.x*.18,d.y*.18,z)),d*float(gp.uniform(.9,2.0)),.14,float(gp.uniform(.55,.95)),float(gp.uniform(.55,1.0)),float(gp.uniform(.45,.75)),(.95,.97,1.0),k)
for x_ in(1.35,-1.35):
    for s_ in(-1,1):
        for k in range(9): a=float(gp.uniform(0,6.28)); d=V((math.cos(a),math.sin(a)*.8+s_*.5,float(gp.uniform(.08,.35)))); puff(T_LAND+float(gp.uniform(0,.07)),(x_+d.x*.15,s_*.95+d.y*.1,.06),d*float(gp.uniform(1.0,2.2)),.18,float(gp.uniform(.6,1.15)),float(gp.uniform(.5,.95)),float(gp.uniform(.40,.68)),(.50,.47,.42),k)
for s_ in(-1,1):
    for k in range(5): puff(T_SNAP+.03*k,(-1.9+.1*k,s_*.7,.75),(float(gp.uniform(-.8,.3)),s_*1.2,float(gp.uniform(.1,.8))),.10,.5,.45,.45,(.95,.97,1.0),k+3)
CHIP=[]
K=Mesh(); K.box((0,0,0),(1,.7,.5),0,ch=.3); cme=bpy.data.meshes.new("chip"); cme.from_pydata(np.concatenate(K.v).tolist(),[],K.f); cme.materials.append(pbr("chip",(.10,.10,.095),0,.9))
for x_ in(1.35,-1.35):
    for s_ in(-1,1):
        for k in range(12): o=bpy.data.objects.new("chip",cme); LK(o); CHIP.append((o,T_LAND+.01,V((x_+float(gp.uniform(-.2,.2)),s_*1.0,.03)),V((float(gp.uniform(-1.4,1.4)),s_*float(gp.uniform(.2,1.8)),float(gp.uniform(1.0,3.0)))),float(gp.uniform(.008,.022)),float(gp.uniform(5,20))))
burst(2.12,C0+V((0,0,.40)),24,2.2,1); burst(T_LAND,(1.35,.95,.05),22,2.6,3); burst(4.35,(.9,.9,.4),16,2.2,4); burst(4.62,(1.7,.75,.45),18,2.2,4); burst(T_SNAP+.06,(-1.95,.5,.95),18,2.0,6)
FL_=bpy.data.lights.new("in","POINT"); FL_.color=(1,.80,.52); FL_.shadow_soft_size=.08; FLO=bpy.data.objects.new("in",FL_); LK(FLO); FLO.visible_glossy=False
NL=bpy.data.lights.new("nl","POINT"); NL.color=(.25,.8,1); NL.shadow_soft_size=.3; NLO=bpy.data.objects.new("nl",NL); LK(NLO); NLO.visible_glossy=False
HLM=pbr("hl",(1,1,1),0,.5,em=1,ec=(.82,.91,1)); HL=[]; HLL=[]; HMS=[]
for y in(.63,-.63):
    m_=pbr("hl",(1,1,1),0,.5,em=1,ec=(.82,.91,1)); HMS.append(m_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]); K=Mesh(); K.box((0,0,0),(.05,.10,.014),0); o=mm("hl",K,[m_]); HL.append((o,y)); l=bpy.data.lights.new("hs","SPOT"); l.color=(.85,.92,1); l.spot_size=1.2; l.spot_blend=.8; o=bpy.data.objects.new("hs",l); LK(o); HLL.append((l,o,y))
RL_=bpy.data.lights.new("rl","AREA"); RL_.color=(1,.03,.03); RL_.shape="RECTANGLE"; RL_.size=.12; RL_.size_y=1.4; RLO=bpy.data.objects.new("rl",RL_); LK(RLO); RLO.matrix_world=Tr(-2.32,0,.62)@Rt(math.radians(78),"Y")
# ---------- 카메라 ----------
CUT=[0,1.10,2.10,3.02,3.62,4.55,5.55,5.95,6.55,6.98,7.45]; HIT=((1.62,.8),(2.12,1.6),(T_LAND,2.6),(4.62,1.0),(T_SNAP,1.8),(6.62,.8)); PF=PHOTO.to_3x3()@V((0,0,-1)); PP=PHOTO.translation
def polar(az,r,z,c=(0,0)): a=math.radians(az); return (c[0]+r*math.cos(a),c[1]+r*math.sin(a),z)
def shake(t,k): a=sum(q*math.exp(-(t-h)*10) for h,q in HIT if t>=h); return a*(math.sin(t*36+k*2.1)*.65+math.sin(t*53+k)*.35)+.16*math.sin(t*2.7+k*1.7)+.09*math.sin(t*6.1+k*2.9)
C=(.3,0)
def camera(t):
    i=sum(t>=c for c in CUT)-1; k=.012
    if i==0: p=kf(t,[(0,(4.65,1.75,1.02)),(1.10,(3.0,1.10,1.05),"in")]); q=kf(t,[(0,(.27,.26,.82)),(1.10,(.30,.05,1.0),"in")]); l=kf(t,[(0,40),(1.10,52,"in")]); ro=kf(t,[(0,0),(1.10,-5,"in")])
    elif i==1: p=polar(kf(t,[(1.10,40),(2.10,24)]),kf(t,[(1.10,1.45),(1.60,1.55),(2.10,2.35,"out")]),kf(t,[(1.10,.34),(2.10,.20)]),C); q=(.3,0,kf(t,[(1.10,.72),(1.45,.52),(2.10,.44)])); l=kf(t,[(1.10,32),(2.10,27)]); ro=kf(t,[(1.10,7),(1.6,3),(2.10,-3)])
    elif i==2: p=polar(kf(t,[(2.10,8),(3.02,40,"out")]),kf(t,[(2.10,2.2),(2.42,1.62,"s"),(3.02,3.1,"in")]),kf(t,[(2.10,.30),(3.02,.45)]),C); q=(kf(t,[(2.10,.3),(3.02,.5)]),0,.36); l=kf(t,[(2.10,25),(2.42,33),(3.02,23,"in")]); ro=kf(t,[(2.10,-13),(2.45,12),(3.02,-6)])
    elif i==3: p=kf(t,[(3.02,(2.65,1.80,.26)),(3.28,(2.75,1.95,.24)),(3.62,(2.95,2.30,.32),"out")]); q=kf(t,[(3.02,(.95,.60,.36)),(3.62,(1.0,.62,.36))]); l=kf(t,[(3.02,24),(3.28,33,"in"),(3.45,24,"out"),(3.62,23)]); ro=kf(t,[(3.02,-10),(3.28,-3),(3.45,7,"out"),(3.62,4)])
    elif i==4: p=polar(kf(t,[(3.62,42),(4.55,24)]),kf(t,[(3.62,3.2),(4.10,4.0),(4.55,5.7,"out")]),kf(t,[(3.62,2.9),(4.10,2.3),(4.55,.85)])); q=(kf(t,[(3.62,0),(4.55,.3)]),kf(t,[(3.62,0),(4.55,.15)]),.45); l=kf(t,[(3.62,31),(3.95,24,"out"),(4.35,31),(4.55,27)]); ro=kf(t,[(3.62,22),(4.2,3),(4.4,-7),(4.55,-2)])
    elif i==5: p=kf(t,[(4.55,(3.3,3.0,1.0)),(5.55,(4.9,2.5,.55),"l")]); q=kf(t,[(4.55,(.0,.55,.60)),(5.05,(.75,.5,.55),"l"),(5.55,(1.6,.3,.48),"l")]); l=kf(t,[(4.55,27),(4.85,41),(5.10,28),(5.35,38),(5.55,27)]); ro=kf(t,[(4.55,10),(5.0,-7),(5.55,8)])
    elif i==6: p=kf(t,[(5.55,(4.7,1.5,.42)),(5.72,(4.25,1.35,.34),"in"),(5.95,(4.8,1.65,.42),"out")]); q=kf(t,[(5.55,(1.9,.10,.40)),(5.95,(1.75,.12,.45))]); l=kf(t,[(5.55,26),(5.72,34,"in"),(5.95,25,"out")]); ro=kf(t,[(5.55,8),(5.72,-2,"in"),(5.95,-4)])
    elif i==7: p=kf(t,[(5.95,(4.6,2.5,1.45)),(6.55,(4.9,2.1,1.20))]); q=kf(t,[(5.95,(.45,.05,.85)),(6.55,(.25,.05,.85))]); l=kf(t,[(5.95,37),(6.55,31)]); ro=kf(t,[(5.95,-6),(6.55,4)])
    elif i==8: p=kf(t,[(6.55,(5.6,1.5,.62)),(6.98,(5.1,1.3,.56))]); q=kf(t,[(6.55,(1.9,.10,.60)),(6.98,(1.9,.12,.60))]); l=kf(t,[(6.55,28),(6.98,34)]); ro=kf(t,[(6.55,4),(6.98,-2)])
    elif i==9: p=kf(t,[(6.98,(-4.5,1.4,2.55)),(7.45,(-4.7,1.0,2.40))]); q=(-2.12,0,.50); l=kf(t,[(6.98,43),(7.45,38)]); ro=kf(t,[(6.98,-7),(7.45,3)])
    else: u=kf(t,[(7.45,0),(8.75,1)]); p=tuple(V((4.6,3.0,.85)).lerp(PP,u)); q=tuple(V((.35,.50,.70)).lerp(PP+PF*8.2,u)); l=kf(t,[(7.45,31),(8.75,PL*1.02),(10.5,PL*1.10,"l")]); ro=kf(t,[(7.45,5),(8.75,0)])
    return look(V(p),V(q),ro+shake(t,2)*.9)@Tr(shake(t,0)*k,shake(t,1)*k,0),l
# ---------- 자세 ----------
def sus(t):
    """바퀴가 닿는 순간 차체가 주저앉았다가 되튄다"""
    a=t-T_LAND; b=t-T_SNAP-.02; z=kf(t,[(2.6,0),(3.0,.07),(T_LAND,.07)]) if a<0 else (.07*math.exp(-a*16)-.075*math.exp(-a*5.5)*math.sin(min(a*13,40)))
    return z-(.022*math.exp(-b*6)*math.sin(b*15) if b>0 else 0)
def antic(t,t0,d,k=.10):
    """뻗기 직전 살짝 당겼다가 튀어나가 조금 넘친 뒤 자리 잡는다"""
    return kf(t,[(t0,0),(t0+d*.28,-k,"s"),(t0+d,1,"b")])
GLS=("glass","window")
def tcov(c): return 4.50+.42*abs(c.x-.1)
FR_=("nose","grille","corner","intakeL","intakeR")
def tpan(k,c): return 4.92+.10*abs(c.y) if k in FR_ else 5.10 if k in("lampL","lampR") else 5.22 if k=="hood" else tcov(c)      # 앞범퍼 먼저, 보닛은 마지막
def pose5(t):
    ch=kf(t,[(2.36,1.24),(2.50,1.21),(2.95,1.80,"s"),(3.26,2.34,"s"),(3.6,2.5)]); seenc=2.36<=t; body=t>=4.45; done=t>=6.70; DZ=Tr(0,0,sus(t))
    dr=kf(t,[(7.60,0),(7.70,-1.2),(8.75,34,"s")]); P=door(max(0,dr)) if dr>0 else {}; P["DR"]=I4; P["WL"]=P.get("DL",I4); P["WR"]=I4
    board(max(ch,1.2),0,P,ALLW if body else (),False,lids=False); [hide(z,True) for z in(ENGK,FRK,FW,ENG,COR,*SEAT,*[o for _,o in SKT])]
    showc=seenc and t<6.70
    for o in CH_:
        if not showc: hide(o,True)
        else: o.matrix_world=DZ@o.matrix_world
    for (x_,s_,w_),(g_,_) in zip(WW,WG):
        u=antic(t,2.55,.72,.06); g=lerp(.34,1,ez(seg(t,2.62,3.22))); fo=1-ez(seg(t,2.72,3.16)); hz=lerp(.30,.345,seg(t,2.6,3.1))*(1 if t>3.0 else 1); hop=.10*math.sin(math.pi*seg(t,2.95,T_LAND))
        m=Tr(x_*lerp(.35,1,max(0,min(1.05,ez(seg(t,2.42,3.0))))),s_*lerp(.10,.88,u),max(.335*g,.345*g)+hop)@Rt(s_*fo*math.pi/2,"X")@Rt(kf(t,[(2.5,0),(T_LAND,17,"l"),(3.9,19.5,"out")]),"Y")@M.Diagonal((g,lerp(.5,1,g),g,1)); vis=seenc and t>2.5 and t<6.70; key(w_,m); hide(w_,not vis); key(g_,m); hide(g_,not vis)
    for o,x in FILL:
        d=abs(x)/1.7; u=antic(t,2.40+.30*d,.55,.08); y=o["y0"]; hide(o,bool(t<2.42+.25*d or t>(5.42 if x>1.5 else 6.70))); un=max(0,u); key(o,DZ@Tr(x*lerp(.18,1,u),y*lerp(.4,1,un),.36*lerp(.6,1,un)+(.10 if x<-.5 else 0)*un)@Rt(math.pi*(1-min(1,un))*(1 if x>0 else -1),"X")@M.Scale(lerp(.35,1,min(1,un)),4)@FM[o.name])
    # ---- 1단계: 인식, 손잡이 수납, 틈새 빛, 모서리 벌어짐 ----
    G=Tr(C0)@GY; up=CHH/2+.072; crk=kf(t,[(1.56,0),(1.60,-.006),(1.74,.052,"b")]); k=kf(t,[(2.08,0),(2.13,-.05),(2.38,1,"b")]); f=kf(t,[(2.46,0),(2.82,1,"in"),(2.90,.94,"out"),(2.98,1,"in")]); trem=.0025*math.sin(t*75)*seg(t,1.30,1.55)*(1-seg(t,2.08,2.12)); jump=.10*math.sin(math.pi*seg(t,2.10,2.38)); hs=[]
    for h,sg in((0,1),(1,-1)):
        a=lerp(sg*90,sg*72,k); a=lerp(a,sg*180,f); m=G@Tr(sg*(crk+(.20-.05)*k+.24*f)+trem,trem*sg,lerp(up,.40,max(0,k))+jump*(1-f)-(.40-.10)*f)@Rt(math.radians(a),"Y"); hs.append(m); vis=t<4.55
        key(SH_[h],m); hide(SH_[h],not vis); key(NEO[h],m); hide(NEO[h],not vis or t<1.28)
        e=kf(t,[(1.56,.55),(1.75,.75),(2.12,.8),(2.40,1,"b")]); key(IN2[h],m@Tr(0,0,lerp(.045,-.055,seg(t,1.6,2.35)))@M.Diagonal((1,1,e*(1-.5*f),1))); hide(IN2[h],bool(t<1.55 or t>3.9))
    cs=kf(t,[(1.56,0),(1.61,-.010),(1.76,.100,"b"),(2.10,.100),(2.40,.045)])
    for o,h,x,y in COR8: q=.707*cs; key(o,hs[h]@Tr(x*(CHH/2-.045+q),y*(CW/2-.045+q),.078+cs*.25)); hide(o,bool(t>=4.55))
    A=G@Tr(0,0,up)@Rt(math.pi/2,"Y"); hr=kf(t,[(0,.43),(.62,.43),(.68,.445),(.76,.43),(1.16,.43),(1.21,.415),(1.40,.505,"b")]); key(HND,A@Tr(hr,0,0)); key(PAD,A@Tr(hr,0,0)); hide(HND,bool(t>1.50)); hide(PAD,bool(t<.62 or t>1.46)); wf=ez(seg(t,1.95,2.12)); key(CWL,A@Tr(-.085*wf,0,0)@M.Diagonal((1,1-.35*wf,1,1))); hide(CWL,bool(t>2.12))
    lift_=0
    # 부채
    st=kf(t,[(2.14,0),(2.46,1,"b")]); um=kf(t,[(2.12,.05),(2.34,1,"b"),(2.60,1),(2.92,.25,"in")]); vis=2.12<t<3.02
    for o,a in BLD: hide(o,not vis); key(o,G@Tr(0,0,.12)@Rt(a*st*(.40+.34*seg(t,2.50,2.8)),"Y")@M.Diagonal((1,1,um,1)))
    hide(HUBF,not vis); key(HUBF,G@Tr(0,0,.12)@Rt(t*9,"Y"))
    # ---- 3단계: 속몸 고리와 판(가운데에서 바깥으로) ----
    T3=3.42
    for o,i in HOOPS:
        x=float(XS[i]); d=abs(x)/2.1; t0=T3+.42*d; u=antic(t,t0,.46,.05); h_=max(0,kf(t,[(t0+.05,.30),(t0+.46,1,"b")])); hide(o,bool(t<T3-.05 or t>(5.42 if x>=1.75 else 6.70))); key(o,DZ@Tr(x*lerp(.22,1,u),0,ZC*lerp(.75,1,h_))@M.Diagonal((1,lerp(.62,1,h_),h_,1)))
    for o,i,j,m,l_ in PLATES:
        x=float(XS[i]); d=abs(x)/2.1; hj=1-abs(j-(NA-1)/2)/((NA-1)/2); t0=T3+.42*d; u=antic(t,t0,.46,.05); h_=max(0,kf(t,[(t0+.05,.30),(t0+.46,1,"b")])); t1=t0+.20+.28*hj; e=kf(t,[(t1,0),(t1+.24,1,"b")])
        hide(o,bool(t<T3-.03+.02*(j%3) or t>6.70)); H_=Tr(x*lerp(.22,1,u)-x,0,0)@Tr(x,0,ZC*lerp(.75,1,h_))@M.Diagonal((1,lerp(.62,1,h_),h_,1))@Tr(-x,0,-ZC); lo,q_,_s=(H_@m).decompose(); gl_=-1.0<x<1.25 and hj>.45; cv=(5.98+(1.45-x)/2.7*.52-.06) if gl_ else 5.46 if 1.0<x<1.75 and hj>.45 else 5.10 if x>=1.75 else tcov(V((x,0,0)))+.16; sk=ez(seg(t,cv,cv+.16)); hide(o,bool(o.hide_render or (x>=1.75 and t>5.42))); hide(o,bool(o.hide_render or (sk>=1 and gl_)))
        key(o,DZ@Tr(lo)@q_.to_matrix().to_4x4()@Tr(-l_/2,0,-.085*sk)@Rt(-math.radians(96*(1-e)),"Y")@Tr(l_/2,0,0)@M.Scale(lerp(.62,1,min(1,h_)),4))
    for z,o in JD: key(z,o.matrix_world.copy()); hide(z,bool(o.hide_render or t>tcov(o.matrix_world.translation)+.2))
    for o,m,a_,b_,h_ in NOSE:
        t1=3.98+.035*abs(a_-4)+.05*b_; e=kf(t,[(t1,0),(t1+.24,1,"b")]); sk=ez(seg(t,5.02,5.22))+2*ez(seg(t,5.28,5.44)); hide(o,bool(t<t1 or t>(5.30 if b_==0 else 5.55))); key(o,DZ@Tr(-.07*sk,0,0)@m@Tr(0,-h_/2,0)@Rt(math.radians(96*(1-e)),"X")@Tr(0,h_/2,0))
    for o,x in CAPS: e=kf(t,[(3.95,0),(4.42,1,"b")]); hide(o,bool(t<3.93 or t>(5.42 if x>0 else 6.70))); key(o,DZ@Tr((x-.22 if x>0 else x)*lerp(.6,1,e),0,.42)@M.Scale(max(.02,e),4))
    # ---- 겉판: 도미노처럼 돌고 미끄러지며 가운데에서 바깥으로 ----
    [hide(q,True) for q,_ in LIN2]; gx=kf(t,[(5.98,1.45),(6.50,-1.25,"l")]); wheelp=t>=6.70
    if body:
        for o,tl,mir,s_ in OB:
            k_=tl["p"]
            if PN[k_].get("wheel"): hide(o,not wheelp); key(o,I4); o.color=(1,0,0,1); continue
            c=V(tl["c"]*s_); n=V(PN[k_]["n"]*s_)
            if k_ in GLS:
                wd_=ez(seg(t,7.46,7.66)) if k_=="window" else 0; hide(o,bool(c.x<gx or wd_>=1)); key(o,Tr(0,-math.copysign(.03,c.y)*wd_,-.42*wd_)); near=math.exp(-max(0,c.x-gx)*5); o.color=(.62+.5*near*(t<6.7),0,0,1); continue
            t0=tpan(k_,c)+.035*((tl["iu"]+2*tl["iv"])%4); e=1-kf(t,[(t0,0),(t0+.40,1,"b")]); hide(o,bool(t<t0))
            if dr>0 and grp(k_,c) in("DL","DR"): o.color=(1,0,0,1); continue
            sg=1 if c.x>.1 else -1; ax=n.cross(V((sg,0,0))); ax=ax.normalized() if ax.length>.2 else V((0,1,0)); low_=k_ in("hood","roof","deck","fender","fenderR","lampL","lampR") or c.z>.70; fa=7 if low_ else 45; hp=c-V((sg*(.45 if k_=="hood" else .16),0,0)); key(o,Tr(0,0,sus(t) if t>T_SNAP else 0)@Tr(n*(.012+(.045 if low_ else .12)*max(0,e))+V((-sg*.40*e,0,0)))@about(hp,M.Rotation(-math.radians(fa*e),4,ax))); lit=seg(t,6.60,6.66); o.color=((.45+.55*lit) if k_ in("lampL","lampR") else 1,.25*max(0,e),0,1)
    # 스플리터·윙·디퓨저: 마지막에 딸깍
    e=kf(t,[(5.50,0),(5.58,-.08),(T_SNAP,1,"in"),(5.78,.90,"out"),(5.84,1,"in")]); hide(SPL,bool(t<5.50)); key(SPL,Tr(lerp(2.02,2.34,e),0,.150)); e2=kf(t,[(5.52,0),(5.60,-.06),(T_SNAP+.06,1,"in"),(5.86,.92,"out"),(5.92,1,"in")]); hide(WING,bool(t<5.50)); key(WING,Tr(lerp(-1.75,-2.02,e2),0,lerp(.84,.98,e2))@Rt(math.radians(-24*(1-e2)),"Y")); hide(DIF,bool(t<5.50)); key(DIF,Tr(lerp(-1.85,-2.12,e2),0,.24)); hide(RFA,bool(t<4.9)); key(RFA,Tr(-2.13,0,.60)); hide(RLA,bool(t<6.90)); key(RLA,Tr(-2.13,0,.60))
    # ---- 4단계 ----
    for o,x in EH: a=abs(x-gx); hide(o,bool(a>.26 or not 5.97<t<6.53))
    wvS.default_value=16; hide(TUB,t<6.70); hide(BDY,t<6.70); hide(LOU,bool(t<6.70 or t>=7.45))
    for z,o in enumerate(SEA): y=.37 if z==0 else -.37; hide(o,t<6.70); key(o,Tr(-.12,y,.22)@Rt(math.radians(kf(t,[(8.35,0),(9.15,30)])) if z==0 else 0,"Z"))
    s1=[kf(t,[(6.58,0),(6.62,1.6),(6.70,.8),(6.9,1)]),kf(t,[(6.72,0),(6.76,1.6),(6.84,.8),(6.98,1)])]
    for (o,y),e_,v_ in zip(HL,HMS,s1): key(o,Tr(1.985,y,.665)); hide(o,v_<=0); e_.default_value=20*v_
    sw=kf(t,[(6.60,-26),(6.80,24),(6.98,0)])
    for (l,o,y),v_ in zip(HLL,s1): l.energy=110*v_; o.matrix_world=Tr(2.30,y,.60)@Rt(math.radians(sw),"Z")@Rt(-math.radians(78),"Y")
    rl=kf(t,[(7.03,0),(7.07,1.5),(7.14,.3),(7.20,1.2),(7.4,1)]); rdS.default_value=14*rl; RL_.energy=9*rl*(t<7.45)
    cy=kf(t,[(.60,0),(.68,14),(.80,5),(.90,14),(1.28,5),(1.36,1.5),(1.50,7),(1.62,12),(2.1,6),(2.6,3.2),(3.3,3.0),(3.38,6),(3.7,2.6),(5.5,2.0)]); cyS.default_value=cy; orS.default_value=kf(t,[(2.5,8),(5.6,8),(7.4,.5)])
    NLO.location=C0+V((.15,.25,.5)); NL.energy=kf(t,[(1.28,0),(1.5,3),(1.66,7),(2.1,3),(2.4,0)]) if t<3 else (18*math.exp(-abs(t-6.24)*5) if 5.95<t<6.6 else 0)
    if t>5.9: NLO.location=V((gx,0,1.75))
    FLO.location=C0+V((0,0,.30)) if t<3.3 else V((0,0,.55)); FL_.energy=kf(t,[(1.56,0),(1.7,5),(2.08,7),(2.16,34,"out"),(2.5,14),(3.3,9),(3.6,28),(4.3,12),(4.8,0)])
    MANv=t<1.10; hide(MAN,not MANv); m,l=camera(t); co.matrix_world=m; cd.lens=l; mp=V((.28,.33,0)) if t<2 else V((-1.55,2.05,0)); dv=m.translation-mp; key(MAN,Tr(mp)@Rt(math.atan2(dv.y,dv.x)+math.pi/2,"Z"))
    for o,t0,p,v,lf in SP_:
        a=t-t0; hide(o,not 0<=a<lf)
        if 0<=a<lf: w_=v+V((0,0,-9.8*a)); q=p+v*a+V((0,0,-4.9*a*a)); q.z=max(q.z,.01); key(o,Tr(q)@V((1,0,0)).rotation_difference(w_).to_matrix().to_4x4()@M.Diagonal((.012*w_.length+.004,.022*(1-a/lf)+.006,.022*(1-a/lf)+.006,1)))
    for o,t0,p,v,s_,w in CHIP:
        a=t-t0; hide(o,not 0<=a<.75)
        if 0<=a<.75: q=p+v*a+V((0,0,-4.9*a*a)); q.z=max(q.z,.008); key(o,Tr(q)@Rt(w*a,"X")@Rt(w*.7*a,"Z")@M.Scale(s_,4))
    Rm=m.to_3x3().to_4x4()
    for o,t0,p,v,s0_,s1_,lf,al,col,sd in PUF:
        a=t-t0; hide(o,not 0<=a<lf)
        if 0<=a<lf: u=a/lf; q=p+v*(1-math.exp(-a*4))/4+V((0,0,.10*a)); key(o,Tr(q)@Rm@Rt(sd*1.3+a*.6,"Z")@M.Scale(s0_+(s1_-s0_)*(1-(1-u)**2.2),4)); o.color=(*col,al*min(1,a*18)*(1-u)**1.5)
for o,x in FILL:
    m=o.matrix_world.copy(); o["y0"]=m.translation.y
FM={o.name:(M.Translation(-o.matrix_world.translation)@o.matrix_world) for o,_ in FILL}
hide(GR,True); cd.clip_start=.03; cd.dof.use_dof=False
ALL=[o for o in S.objects if o.type=="MESH" and o not in(PG,PW,GR,W0,HA,HB2,CWH,CHD,CBT,CBL,FAN,*INN) and o not in KITS]
for o in ALL+[co]: o.rotation_mode="QUATERNION"
def fcs(o):
    a=o.animation_data.action if o.animation_data else None
    if not a: return []
    try: return a.layers[0].strips[0].channelbags[0].fcurves
    except AttributeError: return a.fcurves
def shot(t,out):
    for o in ALL+[co]: o.animation_data_clear()
    i=sum(t>=c for c in CUT); s0=.25/30; d1=s0 if sum(t+s0>=c for c in CUT)==i else 0; d0=s0 if sum(t-s0>=c for c in CUT)==i else 0; pq={}
    for fr,dt in((0,-d0),(2,d1),(1,0)):
        pose5(t+dt); bpy.context.view_layer.update()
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
    a,b,st,w,sp=map(int,sys.argv[1:6]); d=os.environ.get("OUT","f5"); os.makedirs(os.path.join(HERE,d),exist_ok=True); setup(w,round(w*16/9),sp,"gpu" in sys.argv); S.render.film_transparent=False; S.cycles.max_bounces=3; S.cycles.transparent_max_bounces=64; S.render.use_persistent_data=True
    for fr in range(a,b,st):
        o=os.path.join(HERE,d,f"{fr:04d}.png")
        if os.path.exists(o): continue
        q=time.time(); shot(fr/30,o); print(fr,round(time.time()-q,1),flush=True)

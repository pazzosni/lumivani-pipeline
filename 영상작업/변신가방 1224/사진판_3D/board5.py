"""변신 순서 그림. 차 겉판은 문·보닛·앞모습처럼 큰 덩어리 그대로, 경첩 하나로만 움직인다. python board.py 폭배율 샘플 [장면들]"""
import sys; from rig2 import *
SCALE=float(sys.argv[1]); SPP=int(sys.argv[2]); ONLY=[int(x) for x in sys.argv[3].split(",")] if len(sys.argv)>3 else range(1,9)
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
    l=bpy.data.lights.new("gl","POINT"); l.energy=e; l.color=c; l.shadow_soft_size=r; o=bpy.data.objects.new("gl",l); o.location=p; LK(o); GL.append(o)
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
SEAT=[*STS,*STB,DSH]; AT=(1.55,.55)
SH={
1:dict(car="up",at=(3.05,1.18),yaw=20,man=(3.0,1.62),cam=((7.9,3.1,1.05),(3.0,1.42,.80),42,0)),
2:dict(car="flat",at=(1.3,.40),yaw=35,man=(.62,.62),cam=((3.7,1.5,.85),(1.15,.50,.30),32,-3),glow=[]),
3:dict(car="open",at=(1.3,.40),yaw=108,cam=((3.5,1.45,.50),(1.3,.40,.42),32,5),glow=[((1.3,.40,.3),6)]),
4:dict(c=2.02,cam=((2.55,1.75,.38),(.55,.42,.26),22,-6),fill=1),
5:dict(c=3.4,P={},show=(),wp=True,cam=WIDE,man=MP,ln=1),
6:dict(c=3.4,P={},show=ALLW,wp=True,casc=.45,cam=((4.7,3.0,.85),(.75,.45,.55),31,4),ln=1),
7:dict(c=3.4,P=hood(7),show=ALLW,wp=True,cam=((5.0,2.0,.60),(1.55,.28,.62),34,3),ln=1,lit=1),
8:dict(c=3.4,P={},show=ALLW,wp=True,cam=WIDE,man=MP,ln=1,lit=1),
}
if __name__=="__main__":
    hide(GR,True); setup(round(W*SCALE),round(H*SCALE),SPP,"gpu" in sys.argv); cd.dof.use_dof=False
    for i in ONLY:
        q=SH.get(i)
        if not q: continue
        for o in GL: bpy.data.objects.remove(o)
        GL.clear(); board(q.get("c",3.4),0,q.get("P",{}),q.get("show",()),q.get("wp",False),lids=q.get("c",3.4)<2.2)
        
        for o,x in FILL: hide(o,bool(not q.get("fill") or (q.get("c",3.4)<2.3 and abs(x)>1.2)))
        for g in q.get("glow",[]): glow(*g)
        if i==1:
            hide(ho,False); key(ho,BTN.matrix_world.copy()); [hide(z,True) for z,_ in HPL]
        for o,x in FILL:
            if q.get("ln"): hide(o,True)
        liner(q.get("P",{}),bool(q.get("ln")) and i!=8)
        if i==7: [hide(z,True) for z,g_ in LIN2 if g_ in("FL","FR","DL","DR","SL","SR","QL","QR")]
        if q.get("ln"):
            for o in(ENGK,FRK): hide(o,True)
            hide(FW,True)
        if q.get("ln") or q.get("fill")==2: [hide(z,True) for z in SEAT]
        if q.get("T"):
            f_,r_,y_=q["T"]; [key(w_,Tr(x_-(f_ if x_>0 else -r_),s_*(.86-y_),.345)) for x_,s_,w_ in WW]
        [hide(z,True) for z in CAR_]
        if q.get("car"):
            for o in S.objects:
                if o.type=="MESH" and o not in(PG,PW,MAN): hide(o,True)
            carrier(q["car"],q["at"],q["yaw"])
        if q.get("casc") is not None: cascade(q["casc"])
        if q.get("lit"):
            for y in(.63,-.63): lamp((1.985,y,.665),(.05,.10,.014))
        p,l,le,ro=q["cam"]; co.matrix_world=look(p,l,ro); cd.lens=le; cd.clip_start=.02
        mp=q.get("man"); hide(MAN,mp is None)
        if mp: dv=V(p)-V((*mp,0)); key(MAN,Tr(*mp,0)@Rt(math.atan2(dv.y,dv.x)+math.pi/2,"Z"))
        S.render.filepath=os.path.join(HERE,f"s3_{i}.png"); bpy.ops.render.render(write_still=True)

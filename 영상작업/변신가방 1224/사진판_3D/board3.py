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
WIDE=((8.3,3.65,.62),(.5,.36,.80),29,0); MP=(1.15,1.72); REAR=("TOP","DL","DR","QL","QR","SL","SR")
SH={
1:dict(c=.50,cam=((2.55,.70,.42),(.05,-.04,.20),40,-3),glow=[((.0,0,.16),12)]),
2:dict(c=1.22,cam=((2.35,1.05,.60),(.0,-.02,.16),30,4),glow=[((.0,0,.40),5)]),
3:dict(c=2.02,cam=((2.55,1.75,.38),(.55,.42,.26),22,-6),fill=1),
4:dict(c=3.1,cam=((2.75,.75,2.0),(.05,-.02,.35),24,8),fill=1,glow=[((0,0,.9),10)]),
5:dict(c=3.4,P={**door(46)},show=REAR,cam=WIDE,man=MP,fill=1),
6:dict(c=3.4,P=swing(5),show=("FL","FR"),cam=((4.6,1.75,.62),(1.45,.12,.46),27,4),fill=1),
7:dict(c=3.4,P={**door(9),**hood(40)},show=("FL","FR","HOOD",*REAR),wp=True,cam=WIDE,man=MP,fill=1),
8:dict(c=3.4,P={**hood(2.5)},show=("FL","FR","HOOD","WL","WR",*REAR),wp=True,cam=WIDE,man=MP,fill=1),
}
if __name__=="__main__":
    hide(GR,True); setup(round(W*SCALE),round(H*SCALE),SPP,"gpu" in sys.argv); cd.dof.use_dof=False
    for i in ONLY:
        q=SH.get(i)
        if not q: continue
        for o in GL: bpy.data.objects.remove(o)
        GL.clear(); board(q["c"],0,q.get("P",{}),q.get("show",()),q.get("wp",False),lids=q["c"]<2.2)
        
        for o,x in FILL: hide(o,bool(not q.get("fill") or (q["c"]<2.3 and abs(x)>1.2)))
        for g in q.get("glow",[]): glow(*g)
        if i==1:
            hide(ho,False); key(ho,BTN.matrix_world.copy()); [hide(z,True) for z,_ in HPL]
        p,l,le,ro=q["cam"]; co.matrix_world=look(p,l,ro); cd.lens=le; cd.clip_start=.02
        mp=q.get("man"); hide(MAN,mp is None)
        if mp: dv=V(p)-V((*mp,0)); key(MAN,Tr(*mp,0)@Rt(math.atan2(dv.y,dv.x)+math.pi/2,"Z"))
        S.render.filepath=os.path.join(HERE,f"s3_{i}.png"); bpy.ops.render.render(write_still=True)

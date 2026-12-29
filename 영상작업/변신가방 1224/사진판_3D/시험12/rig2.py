import bpy,sys,os,math,numpy as np,cv2
from mathutils import Matrix as M,Vector as V,Quaternion as Qn
from tiles import *
# ---------- 시간표(초, 버튼을 누른 순간=0) ----------
OPEN=(.30,.85); RAIL=(.80,1.45); AXLE=(1.20,1.75); WHEEL=(1.65,2.35); LIFT=(1.75,2.30); END=6.6
T0={"wheelF":0,"wheelR":0,"sill":2.10,"quarter":2.25,"scoop":2.55,"corner":2.45,"grille":2.35,"intakeL":2.70,"intakeR":2.60,"nose":2.95,"fender":3.05,"fenderR":2.95,"lampL":3.45,"lampR":3.35,"hood":3.40,"deck":3.25,"roof":3.65,"glass":3.95,"window":4.10,"door":4.00,"mirrorL":4.75,"mirrorR":4.55}
FLY=.80; SLIDE=(.45,1.05); LOCK=(1.05,1.20)     # 판 하나: 나르기, 서랍처럼 펴기, 눌러 잠그기
ON=5.85
def seg(t,a,b): return min(1,max(0,(t-a)/(b-a)))
def ez(x): return x*x*x*(x*(6*x-15)+10)
def snap(x): return 1-(1-x)**3
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; LK=lambda o:S.collection.objects.link(o)
def setup(w,h,spp,gpu=False):
    S.render.engine="CYCLES"; S.cycles.samples=spp; S.cycles.use_denoising=True; S.render.film_transparent=True; S.view_settings.view_transform="Standard"; S.render.resolution_x=w; S.render.resolution_y=h; S.render.image_settings.color_mode="RGBA"; S.cycles.max_bounces=5; S.cycles.transparent_max_bounces=24; S.render.fps=30
    if gpu:
        pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
        for d in pr.devices: d.use=d.type=="OPTIX"
        S.cycles.device="GPU"
f,cx,cy,cz,yaw,pit,rol=cam; cd=bpy.data.cameras.new("c"); cd.sensor_fit="VERTICAL"; cd.sensor_height=24; cd.lens=24*f*1000/H; co=bpy.data.objects.new("c",cd); LK(co); S.camera=co
a=ray(np.array([[W/2,H/2],[W/2+100,H/2],[W/2,H/2-100.]])); F=V(a[0]).normalized(); R=V(a[1]-a[0]).normalized(); U=V(a[2]-a[0]).normalized(); co.matrix_world=M(((R.x,U.x,-F.x,cx),(R.y,U.y,-F.y,cy),(R.z,U.z,-F.z,cz),(0,0,0,1)))
# 흐린 날 하늘빛: 위는 밝고 땅은 어둡다
wd=bpy.data.worlds.new("w"); S.world=wd; wd.use_nodes=True; n=wd.node_tree; tc=n.nodes.new("ShaderNodeTexCoord"); sx=n.nodes.new("ShaderNodeSeparateXYZ"); cr=n.nodes.new("ShaderNodeValToRGB"); mr=n.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value=-1
n.links.new(tc.outputs["Generated"],sx.inputs[0]); n.links.new(sx.outputs[2],mr.inputs[0]); n.links.new(mr.outputs[0],cr.inputs[0]); n.links.new(cr.outputs[0],n.nodes["Background"].inputs[0]); e=cr.color_ramp.elements; e[0].position=.0; e[0].color=(.10,.10,.095,1); e[1].position=1; e[1].color=(1,1,1.02,1); q=e.new(.48); q.color=(.13,.13,.12,1); q=e.new(.52); q.color=(.35,.38,.40,1); q=e.new(.68); q.color=(.9,.92,.94,1); n.nodes["Background"].inputs[1].default_value=.95
def pbr(nm,c,met,r,em=0,ec=(1,1,1)):
    m=bpy.data.materials.new(nm); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Metallic"].default_value=met; b.inputs["Roughness"].default_value=r; b.inputs["Emission Color"].default_value=(*ec,1); b.inputs["Emission Strength"].default_value=em
    if not em:
        no=nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=14; no.inputs["Detail"].default_value=9; mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value=max(.05,r-.12); mr.inputs["To Max"].default_value=r+.14; nt.links.new(no.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],b.inputs["Roughness"])
    return m
STEEL=pbr("steel",(.42,.43,.44),1,.28); DARK=pbr("dark",(.035,.036,.04),.7,.42); GUN=pbr("gun",(.11,.115,.12),.95,.34); RUB=pbr("rub",(.018,.018,.018),0,.75); SEAT=pbr("seat",(.03,.03,.032),0,.6); BRASS=pbr("brass",(.55,.36,.16),1,.3)
def box(nm,s,m,bev=.006):
    x,y,z=[q/2 for q in s]; me=bpy.data.meshes.new(nm); me.from_pydata([(i,j,k) for i in(-x,x) for j in(-y,y) for k in(-z,z)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o=bpy.data.objects.new(nm,me); LK(o); me.materials.append(m)
    if bev: b=o.modifiers.new("b","BEVEL"); b.width=min(bev,min(s)*.3); b.segments=2
    return o
def cyl(nm,r,l,m,ax="Z",n=32,r2=None):
    import bmesh; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r2 or r,depth=l); 
    if ax=="Y": bmesh.ops.rotate(bm,verts=bm.verts,matrix=M.Rotation(math.pi/2,3,"X"))
    if ax=="X": bmesh.ops.rotate(bm,verts=bm.verts,matrix=M.Rotation(math.pi/2,3,"Y"))
    me=bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(nm,me); LK(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    b=o.modifiers.new("b","BEVEL"); b.width=min(.004,r*.2); b.segments=2; b.limit_method="ANGLE"; return o
# ---------- 사진 재질 ----------
HERE=os.path.dirname(os.path.abspath(__file__))
def mkbleed(src,mask,out):
    t=src.copy(); near=cv2.dilate(mask,k5(17)); bad=(cv2.erode(mask,k5(3))==0)&(near>0); ys,xs=np.where(near>0); s=np.s_[ys.min():ys.max()+1,xs.min():xs.max()+1]; t[s]=cv2.inpaint(src[s],bad[s].astype(np.uint8),3,cv2.INPAINT_TELEA); cv2.imwrite(os.path.basename(out),t); return bpy.data.images.load(out)
BGi=cv2.imread("BG.png"); BGb=cv2.imread("BAG.png"); poly=np.zeros((H,W),np.uint8); cv2.fillPoly(poly,[np.array([(399,880),(404,875),(420,874),(552,891),(554,898),(554,1016),(531,1030),(524,1029),(404,993),(400,985)])],1); hnd=np.zeros((H,W),np.uint8); cv2.polylines(hnd,[np.array([(453,880),(453,866),(458,860),(468,858),(480,859),(489,864),(493,872),(494,886)])],False,1,9)
CAR=mkbleed(im,(lab>0).astype(np.uint8),HERE+"/tex.png"); hd0=cv2.polylines(np.zeros((H,W),np.uint8),[np.array([(453,880),(453,866),(458,860),(468,858),(480,859),(489,864),(493,872),(494,886)])],False,1,7); IDS=bpy.data.images.load(HERE+"/ids.png"); IDS.colorspace_settings.name="Non-Color"
def photo(nm,img,ids=None,layer=0):
    """사진을 스스로 빛나는 색으로 입힌다. 물체 색 r=밝기, g=움직이는 중(1)이면 틈 그늘과 하늘 반사를 더한다, 물체 번호=판 번호"""
    m=bpy.data.materials.new(nm); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); A=n.nodes.new; L=n.links.new; oi=A("ShaderNodeObjectInfo"); se=A("ShaderNodeSeparateColor"); L(oi.outputs["Color"],se.inputs[0])
    T=A("ShaderNodeTexImage"); T.image=img; ao=A("ShaderNodeAmbientOcclusion"); ao.samples=6; ao.inputs["Distance"].default_value=.35; mx=A("ShaderNodeMix"); mx.data_type="FLOAT"; mx.inputs[2].default_value=1; L(se.outputs[2],mx.inputs[0]); L(ao.outputs["AO"],mx.inputs[3]); mu=A("ShaderNodeMath"); mu.operation="MULTIPLY"; L(mx.outputs[0],mu.inputs[0]); L(se.outputs[0],mu.inputs[1])
    em=A("ShaderNodeEmission"); L(T.outputs[0],em.inputs[0]); L(mu.outputs[0],em.inputs[1]); gl=A("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value=.16; fr=A("ShaderNodeFresnel"); fr.inputs[0].default_value=1.45; fm=A("ShaderNodeMath"); fm.operation="MULTIPLY"; L(fr.outputs[0],fm.inputs[0]); L(se.outputs[1],fm.inputs[1]); m1=A("ShaderNodeMixShader"); L(fm.outputs[0],m1.inputs[0]); L(em.outputs[0],m1.inputs[1]); L(gl.outputs[0],m1.inputs[2])
    bk=A("ShaderNodeBsdfPrincipled"); bk.inputs["Base Color"].default_value=(.014,.015,.016,1); bk.inputs["Metallic"].default_value=0; bk.inputs["Roughness"].default_value=.42; bk.inputs["Specular IOR Level"].default_value=.3; g=A("ShaderNodeNewGeometry"); m2=A("ShaderNodeMixShader"); L(g.outputs["Backfacing"],m2.inputs[0]); L((bk if layer else m1).outputs[0],m2.inputs[1]); L(bk.outputs[0],m2.inputs[2]); o=A("ShaderNodeOutputMaterial")
    if ids:
        I=A("ShaderNodeTexImage"); I.image=ids; I.interpolation="Closest"; v=A("ShaderNodeMath"); v.operation="MULTIPLY"; v.inputs[1].default_value=255; L(I.outputs[0],v.inputs[0]); c=A("ShaderNodeMath"); c.operation="COMPARE"; c.inputs[2].default_value=.5; L(v.outputs[0],c.inputs[0]); L(oi.outputs["Object Index"],c.inputs[1])
        if layer: hm_=A("ShaderNodeMath"); hm_.operation="MULTIPLY"; L(c.outputs[0],hm_.inputs[0]); L(se.outputs[1],hm_.inputs[1]); c=hm_
        tr=A("ShaderNodeBsdfTransparent"); m3=A("ShaderNodeMixShader"); fa_=A("ShaderNodeMath"); fa_.operation="MULTIPLY"; L(c.outputs[0],fa_.inputs[0]); L(oi.outputs["Alpha"],fa_.inputs[1]); L(fa_.outputs[0],m3.inputs[0]); L(tr.outputs[0],m3.inputs[1]); L(m2.outputs[0],m3.inputs[2]); L(m3.outputs[0],o.inputs[0])
    else: L(m2.outputs[0],o.inputs[0])
    return m
IDU=bpy.data.images.load(HERE+"/idu.png"); IDU.colorspace_settings.name="Non-Color"; TXU=bpy.data.images.load(HERE+"/texu.png"); MC=photo("car",CAR,IDS); ME=photo("edge",CAR,IDS,1); MCU=photo("caru",TXU,IDU); MEU=photo("edgeu",TXU,IDU,1); hd=np.abs(BGb.astype(int)-BGi).max(2)>16; hr=np.zeros((H,W),np.uint8); cv2.fillPoly(hr,[np.array([(444,882),(444,852),(503,852),(503,892),(486,889),(486,868),(460,866),(460,884)])],1); hr=(hr>0)&hd; ib=np.zeros((H,W),np.uint8); ib[poly>0]=2; up3=lambda q,v:((cv2.GaussianBlur(cv2.resize(q.astype(np.float32),(W*3,H*3),interpolation=cv2.INTER_CUBIC),(0,0),1.8)>.5)*v).astype(np.uint8)
cv2.imwrite("idb.png",up3(poly,2)); cv2.imwrite("idh.png",up3(hr,1)); IDB=bpy.data.images.load(HERE+"/idb.png"); IDH=bpy.data.images.load(HERE+"/idh.png"); IDB.colorspace_settings.name=IDH.colorspace_settings.name="Non-Color"
hb=cv2.dilate((hr>0).astype(np.uint8),k5(5)); hsrc=cv2.inpaint(BGb,hb,5,cv2.INPAINT_TELEA); BAGI=mkbleed(hsrc,poly,HERE+"/texb.png"); BAGH=mkbleed(BGb,(hr>0).astype(np.uint8),HERE+"/texh.png"); MB=photo("bag",BAGI,IDB); MBH=photo("bagh",BAGH,IDH)
MIR=("door","quarter","scoop","sill","deck")
X3,Y3=np.meshgrid(np.arange(W*G),np.arange(H*G)); OB=[]
for j,t in enumerate(TL):
    b=((idu if t.get("under") else ids)==j+1); ys,xs=np.where(b); st=3; x0,x1,yy0,yy1=xs.min()//G-3,xs.max()//G+3,ys.min()//G-3,ys.max()//G+3; gx=np.linspace(x0,x1,max(2,(x1-x0)//st+1)); gy=np.linspace(yy0,yy1,max(2,(yy1-yy0)//st+1)); g=np.stack(np.meshgrid(gx,gy),-1).reshape(-1,2); nx=len(gx); P=PN[t["p"]]
    if P.get("wheel"): r=ray(g); X=cam[1:4]+r*((P["c"][1]-cam[2])/r[:,1])[:,None]
    else: X=surf(t["p"],g)
    dl=cv2.dilate(cv2.resize(b.astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA) if 0 else b[::G,::G].astype(np.uint8),k5(2*st+1)); kp=dl[np.clip(g[:,1].astype(int),0,H-1),np.clip(g[:,0].astype(int),0,W-1)]>0
    fs=[(i,i+nx,i+nx+1,i+1) for r_ in range(len(gy)-1) for i in range(r_*nx,r_*nx+nx-1) if kp[i] or kp[i+1] or kp[i+nx] or kp[i+nx+1]]
    ce=X[kp].mean(0) if kp.any() else X.mean(0); t["c"]=ce; nr=P["n"]
    for mir in ((0,1) if t["p"] in MIR else (0,)):
        s=np.array([1,-1,1]) if mir else np.ones(3); vs=[]; ff=[]; mi=[]
        for q,dp in enumerate((0,-.007,-.014)):
            vs+=((X+nr*dp)*s).tolist(); o_=q*len(X); ff+=[tuple(o_+z for z in (fc[::-1] if mir else fc)) for fc in fs]; mi+=[0 if q==0 else 1]*len(fs)
        me=bpy.data.meshes.new("t"); me.from_pydata(vs,[],ff); uv=me.uv_layers.new(); ga=np.tile(g,(3,1))
        for l in me.loops: q=ga[l.vertex_index]; uv.data[l.index].uv=((q[0]+.5)/W,1-(q[1]+.5)/H)
        me.materials.append(MCU if t.get("under") else MC); me.materials.append(MEU if t.get("under") else ME)
        for p,k in zip(me.polygons,mi): p.material_index=k; p.use_smooth=True
        o=bpy.data.objects.new(f"{t['p']}_{j}_{mir}",me); LK(o); o.pass_index=j+1; o.visible_shadow=True; OB.append((o,t,mir,s))
# ---------- 가방 ----------
gp=ray(np.array([[401,993],[530,1030],[553,1019]],float)); B=[V(cam[1:4]+r*(-cam[3]/r[2])) for r in gp]; B.append(B[0]+B[2]-B[1]); HB=.462; bw=(B[1]-B[0]).normalized(); bn=V((bw.y,-bw.x,0)); bc=(B[0]+B[2])/2+V((0,0,HB/2)); BL=(B[1]-B[0]).length
def bagmesh(nm,quads,m):
    vs=[p for q in quads for p in q]; me=bpy.data.meshes.new(nm); me.from_pydata([tuple(v) for v in vs],[],[(4*i,4*i+1,4*i+2,4*i+3) for i in range(len(quads))]); uv=me.uv_layers.new(); p,_=proj(cam,np.array([tuple(v) for v in vs]))
    for l in me.loops: q=p[l.vertex_index]; uv.data[l.index].uv=((q[0]+.5)/W,1-(q[1]+.5)/H)
    me.materials.append(m); o=bpy.data.objects.new(nm,me); LK(o); return o
z=V((0,0,HB)); hf=lambda a,b:(a+b)/2; m1,m0=hf(B[1],B[2]),hf(B[0],B[3])
FRONT=bagmesh("bf",[(B[0],B[1],B[1]+z,B[0]+z),(B[1],m1,m1+z,B[1]+z),(B[0]+z,B[1]+z,m1+z,m0+z),(B[1],B[0],m0,m1)],MB); BACK=bagmesh("bb",[(m1,B[2],B[2]+z,m1+z),(m0+z,m1+z,B[2]+z,B[3]+z)],MB); BACK2=bagmesh("bb2",[(B[2],B[3],B[3]+z,B[2]+z),(B[3],m0,m0+z,B[3]+z),(m0+z*.99,m1+z*.99,B[2]+z*.99,B[3]+z*.99),(m1,B[2],B[2]+z*.99,m1+z*.99)],GUN); FRONT2=bagmesh("bf2",[tuple(p_-bn*.004 for p_ in q_) for q_ in((B[0]+z*.99,B[1]+z*.99,m1+z*.99,m0+z*.99),(B[0],B[1],B[1]+z*.99,B[0]+z*.99))],GUN)
RB=M((( bw.x,-bn.x,0,0),(bw.y,-bn.y,0,0),(0,0,1,0),(0,0,0,1))).to_quaternion()
LIN=[box(f"lin{i}",(BL-.05,.008,HB-.05),DARK) for i in range(2)]; HI=[cyl(f"hin{i}",.012,.10,STEEL,"X") for i in range(4)]
FRONT.pass_index=BACK.pass_index=2; topc=hf(hf(B[0],B[1]),hf(B[2],B[3]))+z
cu=bpy.data.curves.new("h","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.017; cu.bevel_resolution=5; sp=cu.splines.new("POLY"); hp=[(-.13,-.005),(-.13,.06),(-.122,.085),(-.10,.103),(-.07,.11),(.07,.11),(.10,.103),(.122,.085),(.13,.06),(.13,-.005)]; sp.points.add(len(hp)-1)
for q_,(x_,z_) in zip(sp.points,hp): q_.co=(x_,0,z_,1)
hc=bpy.data.objects.new("hc",cu); LK(hc); hme=bpy.data.meshes.new_from_object(hc.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(hc); ho=bpy.data.objects.new("handle",hme); LK(ho); hme.materials.clear(); hme.materials.append(GUN)
for p in hme.polygons: p.use_smooth=True
hq=ray(np.array([[440,900],[508,900],[508,848],[440,848]],float)); hq=[V(cam[1:4]+r_*((V(topc)-V(cam[1:4])).dot(bn)/V(r_).dot(bn))) for r_ in hq]; HPL=[]
for d_ in (.0,-.008,-.016,-.024): HPH=bagmesh("hp",[tuple(hq)],MBH); HPH.pass_index=1; HPL.append((HPH,d_))
HP=[(ho,V((-.02,0,0)))]
BTN=cyl("btn",.024,.014,pbr("btn",(.2,.2,.2),.5,.3,3,(1,.55,.2)),"Z")
# ---------- 뼈대 ----------
CH=.20; core=box("core",(.62,.17,.10),GUN,.012); RL=[(s,d,k,box("rl",(.62,.075-.012*k,.075-.012*k),[GUN,STEEL,DARK][k],.008)) for s in(-1,1) for d in(-1,1) for k in range(3)]
XB=[(x_,box("xb",(.05,.60,.05),STEEL,.008)) for x_ in(-1.35,-.75,.75,1.35,1.95,-1.95)]
AX=[(x_,s,k,cyl("ax",.040-.008*k,.42,[GUN,STEEL,STEEL][k],"Y")) for x_ in(1.35,-1.35) for s in(-1,1) for k in range(3)]
HUB=[(x_,s,cyl("hub",.085,.10,STEEL,"Y"),cyl("disc",.215,.03,STEEL,"Y",48),cyl("tyre",.335,.25,RUB,"Y",64),cyl("rim",.235,.012,GUN,"Y",48),[box("spk",(.052,.014,.225),STEEL,.004) for _ in range(5)]) for x_ in(1.35,-1.35) for s in(-1,1)]
SP=[(x_,s,cyl("sp",.026,.20,STEEL,"Z")) for x_ in(1.35,-1.35) for s in(-1,1)]
FLR=[(i,box("fl",(.60,1.30,.018),DARK)) for i in range(5)]
ENG=box("eng",(.70,.75,.34),GUN,.03); STS=[box("st",(.42,.44,.18),SEAT,.05) for _ in(0,1)]; STB=[box("sb",(.14,.44,.55),SEAT,.05) for _ in(0,1)]; DSH=box("dsh",(.22,1.15,.10),SEAT,.04); FW=box("fw",(.04,1.3,.36),DARK)
SKT=[(s_,box("skt",(1.9,.02,.42),DARK)) for s_ in(-1,1)]; ARM=[]
for k in N:
    if k in T0 and T0[k]:
        for mir in ((0,1) if k in MIR else (0,)): ARM.append((k,mir,cyl("a1",.022,1,GUN,"Z",16),cyl("a2",.014,1,STEEL,"Z",16),cyl("a3",.034,.05,BRASS,"X",20)))
GR=box("ground",(24,24,.002),pbr("gr",(.12,.12,.115),0,.9),0); GR.location=(0,0,-.001); GR.is_shadow_catcher=True
def key(o,m,sc=1): o.matrix_world=m@M.Scale(sc,4) if sc!=1 else m
def hide(o,h): o.hide_render=h
Tr=lambda *v:M.Translation(V(v[0]) if len(v)==1 else V(v)); Rt=lambda a,ax:M.Rotation(a,4,ax)
def about(c,m): return Tr(c)@m@Tr(-V(c))
def lift(t): return -.115*(1-ez(seg(t,*LIFT)))
def panelpose(k,mir,t):
    """판 전체의 자리: 가방 속 묶음 → 바깥쪽으로 크게 돌아 → 제자리 앞 → 눌러 잠금"""
    P=PN[k]; t0=T0[k]; e=ez(seg(t,t0,t0+FLY)); lk=snap(seg(t,t0+LOCK[0],t0+LOCK[1])); s=np.array([1,-1,1]) if mir else np.ones(3); c=V(P["c"]*s); nn=V(P["n"]*s); u,v=V(P["U"]*s),V(P["V"]*s)
    w=v if not mir else -v; w=nn.cross(u); Rf=M((u,w,nn)).transposed().to_quaternion(); i=N.index(k); st=V((bc.x+(.22 if c.x>0 else -.22),.08*(1 if c.y>=0 else -1),.24+.012*(i%7))); R0=M((V((1,0,0)),V((0,1,0)),V((0,0,1)))).transposed().to_quaternion()
    out=c+nn*.22+V((0,0,.05)); mid=(st+out)/2+V((0,0,.28))+nn*.12; p=st*(1-e)**2+mid*2*e*(1-e)+out*e*e; p=p.lerp(c+nn*.02,ez(seg(t,t0+.62,t0+LOCK[0]))) if t>t0+.62 else p; p=p.lerp(c,lk); q=R0.slerp(Rf,ez(seg(t,t0+.08,t0+FLY)))
    return Tr(p)@(q@Rf.inverted()).to_matrix().to_4x4()@Tr(-c),p,q,nn
def pose(t):
    o_=ez(seg(t,*OPEN)); ax=bw; te=ez(seg(t,1.25,1.80)); SH=lambda a:Tr(-bn*a*.40*te+V((0,0,.03*te*(1.4 if a>0 else 1)+.06*ez(seg(t,*LIFT)))))
    for o,a_,pv in ((FRONT,1,hf(B[0],B[1])),(FRONT2,1,hf(B[0],B[1])),(BACK,-1,hf(B[2],B[3])),(BACK2,-1,hf(B[2],B[3]))):
        key(o,SH(a_)@about(pv,M.Rotation(a_*math.pi/2*o_*.985,4,ax))); o.color=(1-.25*o_ if a_>0 else 1+.0*o_,o_,o_,1)
    for i,(o,pv,a_) in enumerate(((LIN[0],hf(B[0],B[1]),1),(LIN[1],hf(B[2],B[3]),-1))): key(o,SH(-1)@about(pv,M.Rotation(a_*math.pi/2*o_*.985,4,ax))@Tr(pv+V((0,0,HB/2))-bn*.012*a_)@RB.to_matrix().to_4x4())
    for i,o in enumerate(HI): pv=(hf(B[0],B[1]) if i<2 else hf(B[2],B[3])); key(o,Tr(pv+bn*(-.03 if i<2 else .03)+bw*(.28*(1 if i%2 else -1))+V((0,0,.014)))@RB.to_matrix().to_4x4()); hide(o,t>LIFT[0]+.3)
    hm=SH(a_)@about(hf(B[2],B[3]),M.Rotation(-math.pi/2*o_*.985,4,ax))
    for o,p in HP: key(o,hm@Tr(topc)@RB.to_matrix().to_4x4()@Tr(p))
    [key(q_,hm@Tr(bn*d_)) for q_,d_ in HPL]; 
    for q_,_ in HPL: q_.color=(1,1,o_,1)  # 서 있을 때 겹친 손잡이 판끼리 드리우는 검은 그늘을 끈다
    hide(ho,True); [hide(q_,t>LIFT[0]+.3) for q_,_ in HPL]; hide(BTN,t<.16); hide(BACK2,t<.42); hide(FRONT2,t<.42); [hide(q_,t<.36) for q_ in LIN]
    bm=hm@Tr(topc+bw*(-.0)+V((0,0,.004-.006*math.sin(math.pi*seg(t,-.12,.12)))))@RB.to_matrix().to_4x4(); key(BTN,bm)
    w=ez(seg(t,*WHEEL)); w0=ez(seg(t,.95,1.45)); fc=.09+.21*w0+.70*w; dz=lift(t); r=ez(seg(t,*RAIL)); a_=ez(seg(t,*AXLE)); vis=t<OPEN[0]
    grow=.55+.45*r; cq=ez(seg(t,.50,.86)); key(core,Tr(bc.x*(1-r),bc.y*(1-cq),CH+dz)@Rt(math.atan2(bw.y,bw.x)*(1-cq),"Z")@M.Diagonal((1,1+.7*r,1,1))); hide(core,t<OPEN[0])
    base=bc.x*(1-r)
    for s,d,k,o in RL: key(o,Tr(base+d*r*(.36+.56*k+.02),s*(.045+.225*r),CH+dz)); hide(o,t<.86)
    for x_,o in XB: q=ez(seg(t,RAIL[0]+.25*abs(x_)/2,RAIL[1]+.1)); key(o,Tr(base+x_*q,0,CH+dz)@M.Diagonal((1,.25+.75*r,1,1))); hide(o,t<.86)
    for x_,s,k,o in AX: key(o,Tr(base+x_*r,s*(.055+.145*a_+a_*(.02+.24*k)),CH+dz+(.345-CH)*a_*w)@M.Diagonal((1,.12+.88*a_,1,1))); hide(o,t<.86)
    for x_,s,h,d,ty,rm,sk in HUB:
        p=(base+x_*r,s*(.07+.81*a_),max(.345*fc,CH+dz+(.345-CH)*a_*w)); g_=fc; yw=.10+.45*w0+.45*w
        key(h,Tr(p)@M.Diagonal((.35+.65*w0,.5+.5*w0,.35+.65*w0,1))); key(d,Tr(p[0],p[1]-s*.125*yw-s*.006,p[2])@M.Diagonal((g_,1,g_,1))); key(ty,Tr(p[0],p[1]-s*.01*w,p[2])@M.Diagonal((g_*(1-.04*w),yw,g_*(1-.04*w),1))); [hide(q,t<.95 or (q not in(h,d,ty) and t>WHEEL[1]+.24)) for q in(h,d,ty,rm,*sk)]; yo=p[1]+s*(.125*yw+.002); key(rm,Tr(p[0],yo,p[2])@M.Diagonal((g_,1,g_,1))); [key(q,Tr(p[0],yo+s*.006,p[2])@M.Rotation(2*math.pi*j_/5+2.4*(1-w),4,"Y")@M.Diagonal((g_,1,g_,1))@Tr(0,0,.118)) for j_,q in enumerate(sk)]
    for x_,s,o in SP: key(o,Tr(base+x_*r,s*(.10+.36*a_),CH+dz+(.345-CH)*a_*w+.075*a_)@Rt(s*.35,"X")@M.Scale(max(.05,a_),4)); hide(o,t<AXLE[0]+.05)
    fl=ez(seg(t,1.35,2.05))
    for i,o in FLR: key(o,Tr((i-2)*.50*fl*.96,0,CH-.05+dz+.004*i)@M.Diagonal((.6+.4*fl,.25+.75*fl,1,1))); hide(o,t<1.3)
    en=ez(seg(t,1.95,2.55)); key(ENG,Tr(-1.0*en,0,CH+dz+.05+.20*en)@M.Diagonal((.4+.6*en,.4+.6*en,.25+.75*en,1))); hide(ENG,t<1.9); key(DSH,Tr(.62*en,0,CH+dz+.05+.38*en)@M.Diagonal((.4+.6*en,.3+.7*en,.6+.4*en,1))); hide(DSH,t<1.9); key(FW,Tr(.80*en,0,CH+dz+.10*en+.06)@M.Diagonal((1,.3+.7*en,.2+.8*en,1))); hide(FW,t<1.9)
    [(key(o,Tr(.03,s_*.80*en,CH+dz+.19*en)@M.Diagonal((.3+.7*en,1,.1+.9*en,1))),hide(o,t<1.95)) for s_,o in SKT]
    se=ez(seg(t,2.2,2.8)); sb=ez(seg(t,2.6,3.2))
    for i,s in enumerate((-1,1)): key(STS[i],Tr(-.10,s*.36*se,CH+dz+.05+.07*se)@M.Diagonal((1,.5+.5*se,.3+.7*se,1))); key(STB[i],Tr(-.30,s*.36*se,CH+dz+.10)@Rt(-math.radians(88-68*sb),"Y")@Tr(0,0,.27)); hide(STS[i],t<2.2); hide(STB[i],t<2.25)
    pp={}
    for o,tl,mir,s in OB:
        k=tl["p"]; P=PN[k]
        if P.get("wheel"):
            e=seg(t,WHEEL[1]+.02,WHEEL[1]+.20); C=V(P["c"]*s); key(o,M.Identity(4)); hide(o,t<WHEEL[1]+.02); mv=1-seg(t,WHEEL[1],WHEEL[1]+.3); o.color=(1,mv,0,e); continue
        t0=T0[k]
        if (k,mir) not in pp: pp[k,mir]=panelpose(k,mir,t)
        A,p,q,nn=pp[k,mir]; hide(o,t<t0); u,v=V(P["U"]*s),V(P["V"]*s); nu,nv=P["nn"]; ru,rv=(nu-1)/2,(nv-1)/2; d=SLIDE[1]-SLIDE[0]
        eu=ez(seg(t,t0+SLIDE[0],t0+SLIDE[0]+d*.55)); ev=ez(seg(t,t0+SLIDE[0]+d*.40,t0+SLIDE[1])); lk=snap(seg(t,t0+LOCK[0],t0+LOCK[1])); lay=abs(tl["iu"]-ru)*max(min(1,(1-eu)*12),.32*(1-lk))+abs(tl["iv"]-rv)*max(min(1,(1-ev)*12),.32*(1-lk))*2+(1-lk)*.5*((tl["iu"]+tl["iv"])%2)+(.15*(1-lk) if tl.get("under") else 0)+.010*(tl["iu"]%2+2*(tl["iv"]%2))
        off=-u*(tl["iu"]-ru)*P["cell"][0]*(1-eu)-v*(tl["iv"]-rv)*P["cell"][1]*(1-ev)-nn*.056*lay; sc=.62+.38*ez(seg(t,t0,t0+.5)); c=V(P["c"]*s); key(o,A@about(c,M.Scale(sc,4))@Tr(off)); ez0=(A.to_3x3()@nn).z; g_=(.55+.45*max(0,ez0))/(.55+.45*max(0,nn.z)); mv=1-seg(t,t0+LOCK[0],t0+LOCK[1]+.15); g_=min(1.35,g_)*(1-.0*mv)
        if k in("lampL","lampR"): g_*=.35+.65*seg(t,ON,ON+.06)
        o.color=(g_,mv,.8*(1-ez(seg(t,t0+.75,t0+LOCK[0]))),1)
    for k,mir,a1,a2,a3 in ARM:
        t0=T0[k]; h=t<t0+.02 or t>t0+LOCK[0]+.08; [hide(q,h) for q in(a1,a2,a3)]
        if h: continue
        A,p,q,nn=pp[k,mir]; c=V(PN[k]["c"]*(np.array([1,-1,1]) if mir else 1)); an=V((max(-1.5,min(1.5,c.x*.75)),.25*(1 if c.y>0 else -1 if c.y<0 else 0),CH+.03+dz)); tip=p-(q@V((0,0,1)))*.035; d=tip-an; L=max(.05,d.length); rq=V((0,0,1)).rotation_difference(d).to_matrix().to_4x4(); l1=min(.55*L,.6)
        key(a1,Tr(an)@rq@Tr(0,0,l1/2)@M.Diagonal((1,1,l1,1))); key(a2,Tr(an)@rq@Tr(0,0,(L+l1*.5)/2)@M.Diagonal((1,1,L-l1*.5,1))); key(a3,Tr(an))
def border(x0,y0,x1,y1): S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x=x0/W; S.render.border_max_x=x1/W; S.render.border_min_y=1-y1/H; S.render.border_max_y=1-y0/H
MOV=[o for o in S.objects if o.type=="MESH" and o is not GR]
for o in MOV: o.rotation_mode="QUATERNION"
def render(t,out,blur=False):
    if blur:
        for o in MOV: o.animation_data_clear()
        pq={}
        for fr,dt in ((0,-1/30),(2,1/30),(1,0)):
            pose(t+dt)
            for o in MOV:
                if o.hide_render: continue
                q=o.rotation_quaternion.copy()
                if o in pq and pq[o].dot(q)<0: q.negate(); o.rotation_quaternion=q
                pq[o]=q
                for c in("location","rotation_quaternion","scale"): o.keyframe_insert(c,frame=fr)
        for o in MOV:
            if o.animation_data and o.animation_data.action:
                try: cs=o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves
                except AttributeError: cs=o.animation_data.action.fcurves
                for c in cs:
                    for k in c.keyframe_points: k.interpolation="LINEAR"
        S.frame_set(1); S.render.use_motion_blur=True; S.render.motion_blur_shutter=.5
    else: pose(t)
    S.render.filepath=out; bpy.ops.render.render(write_still=True)

"""가방 → 거대한 기계 → 차. 큰 뼈대 셋(뒤/가운데/앞)이 접혀 있다가 일어서고 엎어진다. 부품은 모두 마지막 차 자리에서 만들고 뼈대에 매달려 움직인다.
python mech.py 시작장 끝장 폭 샘플 [gpu] [간격]"""
import sys; from rig2 import *
from kit import Mesh,module,rotm
END=8.0; R_,M_,F_=0,1,2; I4=M.Identity(4)
for o in list(S.objects):
    if o.type=="MESH" and o not in [q[0] for q in OB]+[FRONT,FRONT2,BACK,BACK2,BTN]+LIN+[q for q,_ in HPL]: bpy.data.objects.remove(o)
PAINT=pbr("paint",(.20,.21,.225),.9,.22); HOSE=pbr("hose",(.02,.02,.022),0,.5); LSTEEL=pbr("ls",(.55,.56,.57),1,.24); MID=pbr("mid",(.33,.335,.345),1,.32); DK=pbr("dk",(.085,.088,.095),.9,.36); MATS=[DK,LSTEEL,BRASS,HOSE,MID,PAINT,RUB]
def obj(nm,K):
    me=bpy.data.meshes.new(nm); me.from_pydata(K.v and np.concatenate(K.v).tolist(),[],K.f); [me.materials.append(m) for m in MATS]; me.polygons.foreach_set("material_index",K.m); o=bpy.data.objects.new(nm,me); LK(o); o.rotation_mode="QUATERNION"; return o
def inst(nm,o): q=bpy.data.objects.new(nm,o.data); LK(q); q.rotation_mode="QUATERNION"; return q
def lerp(a,b,u): return a+(b-a)*u
def kf(t,K):
    """(시각,값) 사이를 매끄럽게. 세 번째 값 'b'면 뒤로 살짝 넘쳤다 돌아온다"""
    if t<=K[0][0]: return K[0][1]
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); m=b[2] if len(b)>2 else "s"
            u={"s":ez(u),"in":u**2.6,"out":1-(1-u)**3,"l":u,"b":1+2.4*(u-1)**3+1.4*(u-1)**2}[m]; return lerp(a[1],b[1],u)
    return K[-1][1]
def bounce(t,t0,a,f,d): return a*math.exp(-(t-t0)*d)*math.sin((t-t0)*f) if t>t0 else 0
# ---------- 큰 뼈대 ----------
Pr,Hm,Hf=V((-1.35,0,.345)),V((-.45,0,.42)),V((.78,0,.46)); SLAM=4.95
aR=[(0,84),(.9,84),(1.55,38,"out"),(2.15,30),(2.4,29),(3.45,78,"s"),(4.0,83),(SLAM,0,"in")]
aM=[(0,-150),(.95,-150),(1.75,-14,"out"),(2.4,-20),(3.4,12),(4.0,16),(SLAM-.03,0,"in")]
aF=[(0,150),(1.05,150),(1.95,-6,"out"),(2.4,-36),(3.05,-66),(3.65,-14),(4.05,2),(4.45,-22),(SLAM,0,"in")]
SCL=[(0,.14),(.45,.14),(.85,.21,"out"),(1.0,.22),(1.5,.44,"out"),(1.75,.46),(2.3,.74,"out"),(2.5,.75),(3.45,1.0,"s")]
RX=[(0,1.37),(1.0,1.34),(2.4,.60),(3.6,0)]; RY=[(0,-.15),(1.2,-.15),(3.0,0)]; RZ=[(0,150),(.9,150),(2.2,30,"out"),(3.15,-20),(3.85,15),(4.3,7),(SLAM,0,"in")]; ROLL=[(0,0),(2.0,0),(2.6,-10),(3.2,9),(3.8,-6),(SLAM,0)]
def Ry(a): return M.Rotation(-math.radians(a),4,"Y")
def bones(t):
    s=kf(t,SCL); lift=bounce(t,SLAM,-.055,17,4.2)+ (.09*math.exp(-((t-.95)/.14)**2) if t<2 else 0); base=V((-1.35+kf(t,RX),kf(t,RY),(.345 if s>.2 else .345)*s+lift*(t>SLAM)))
    G=Tr(base)@Rt(math.radians(kf(t,RZ)),"Z")@Rt(math.radians(kf(t,ROLL)),"X")@M.Scale(s,4)@Tr(-Pr)
    r=G@about(Pr,Ry(kf(t,aR)+bounce(t,SLAM,-1.1,15,4)+(1.3*math.sin(t*9)*(2.4<t<4.2)))); m=r@about(Hm,Ry(kf(t,aM))); f=m@about(Hf,Ry(kf(t,aF)+(2*math.sin(t*7+1)*(2.4<t<4.2)))); return [r,m,f]
RNG=np.random.default_rng(3); PARTS=[]
KIT=[obj(f"kit{i}",module(10+i,.62,.62,.40,1.25)) for i in range(7)]; KS=[obj(f"ks{i}",module(40+i,.40,.26,.26,.7)) for i in range(5)]
[hide(o,True) for o in KIT+KS]
def place(b,c,d,big=True):
    k=KIT if big else KS; i=len(PARTS); o=inst(f"m{i}",k[int(RNG.integers(len(k)))]); b0=(.62,.62,.40) if big else (.40,.26,.26); fl=[int(q) for q in RNG.choice([-1,1],3)]; fl[2]=fl[0]*fl[1]; rest=Tr(c)@M.Diagonal((fl[0]*d[0]/b0[0],fl[1]*d[1]/b0[1],fl[2]*d[2]/b0[2],1))
    ax=int(RNG.integers(3)); e=V((0,0,0)); e[(ax+1)%3]=RNG.choice([-1,1])*d[(ax+1)%3]/2; PARTS.append(dict(o=o,b=b,rest=rest,c=V(c),e=V(c)+e,ax="XYZ"[ax],a=float(RNG.choice([-1,1])*RNG.uniform(1.5,3.0)),t0=0,d=float(RNG.uniform(.55,.95)),big=big))
HV={R_:V((-1.0,0,.45)),M_:V((.1,0,.32)),F_:V((1.4,0,.42))}
for x in(-1.72,-1.08,-.55):
    for y in(-.31,.31): place(R_,(x,y,.38),(.60,.60,.36)); 
for x in(-1.35,-.8): 
    for y in(-.30,.30): place(R_,(x,y,.67),(.52,.55,.24))
for x in(-.15,.42):
    for y in(-.42,.42): place(M_,(x,y,.30),(.56,.70,.26))
place(M_,(.1,0,.50),(1.0,.30,.22))
for x in(1.0,1.55): 
    for y in(-.28,.28): place(F_,(x,y,.42),(.54,.55,.34))
for y in(-.42,.42): place(F_,(1.95,y*.72,.36),(.40,.56,.24))
place(F_,(1.25,0,.50),(1.1,.26,.26)); place(R_,(-.75,0,.55),(.7,.28,.34))
for b,xs,y,z in((R_,(-1.8,-.95,-.65),.70,.52),(M_,(-.3,.1,.5),.80,.38),(F_,(.95,1.75,1.9),.56,.40)):
    for x in xs:
        for s in(-1,1): place(b,(x,s*y,z),(.42,.24,.24),False)
for b,x,z in((R_,-1.1,.24),(R_,-.7,.80),(M_,.3,.18),(M_,-.2,.56),(F_,1.3,.60),(F_,1.7,.22),(F_,1.05,.22)):
    for s in(-1,1): place(b,(x,s*.22,z),(.42,.28,.16),False)
for p in PARTS: q=(p["c"]-HV[p["b"]]).length; p["t0"]=float({R_:1.35,M_:1.75,F_:2.05}[p["b"]]+q*.75+RNG.uniform(0,.75)+(0 if p["big"] else .35))
# 레일: 윤곽을 먼저 뻗는다
RAILS=[]
for b,x0,x1 in((R_,-1.9,-.45),(M_,-.5,.78),(F_,.75,2.15)):
    for s in(-1,1):
        for z in(.30,.52): K=Mesh(); K.box((0,0,0),(1,.07,.075),4); [K.box((u,0,.0),(.035,.095,.10),1) for u in np.linspace(-.45,.45,7)]; K.cyl((0,s*.05,.05),.012,.96,"X",1,10); RAILS.append((obj("rail",K),b,x0,x1,s*(.20 if z<.4 else .13),z))
# 바퀴와 팔
def wheelmesh():
    K=Mesh(); K.cyl((0,0,0),.335,.25,"Y",6,56,prof=[(.235,-.5),(.315,-.5),(.335,-.36),(.335,.36),(.315,.5),(.235,.5)]); 
    for i in range(56): a=2*math.pi*i/56; K.box((.333*math.cos(a),0,.333*math.sin(a)),(.012,.20,.018),6,rotm("Y",-a),ch=.05)
    K.cyl((0,0,0),.238,.21,"Y",0,48,prof=[(.21,-.5),(.238,-.5),(.238,.5),(.21,.5)]); K.cyl((0,-.02,0),.15,.03,"Y",1,40); K.cyl((0,0,0),.05,.23,"Y",4,20)
    for sd in(-1,1):
        for i in range(10): a=2*math.pi*i/10+.12*(i%2); K.box((.13*math.cos(a),sd*.095,.13*math.sin(a)),(.21,.018,.026),4,rotm("Y",-a))
        [K.cyl((.035*math.cos(a),sd*.115,.035*math.sin(a)),.008,.02,"Y",1,6) for a in np.arange(5)*1.2566]
    return K
W0=obj("wh",wheelmesh()); hide(W0,True); WH=[(inst("wh",W0),F_ if x>0 else R_,x,s) for x in(1.35,-1.35) for s in(-1,1)]
def armmesh(r):
    K=Mesh(); K.box((0,0,0),(r*1.7,r*1.5,.92),4); K.cyl((r*1.25,0,.04),r*.42,.66,"Z",0,16); K.cyl((r*1.25,0,.2),r*.25,.7,"Z",1,14); K.cyl((-r*1.2,0,0),r*.3,.8,"Z",2,12)
    for z in(-.46,.46): K.cyl((0,0,z),r*1.25,r*2.5,"Y",0,24); K.gear((0,r*1.4,z),r*1.1,r*.4,"Y",1,16)
    for z in np.linspace(-.32,.32,6): K.box((0,0,z),(r*2.0,r*1.75,.035),1)
    K.pipe([(-r,r*.6,-.4),(-r*1.6,r,-.1),(-r*1.4,r*.9,.2),(-r,r*.6,.42)],r*.13,3); return K
A1=obj("arm1",armmesh(.085)); A2=obj("arm2",armmesh(.065)); hide(A1,True); hide(A2,True); ARMS=[(inst("a1",A1),inst("a2",A2)) for _ in WH]
# 톱니, 피스톤, 비늘판
def gearmesh(r,m): K=Mesh(); K.gear((0,0,0),r,.05,"Y",m,20); K.cyl((0,0,0),r*.45,.09,"Y",4,20); return K
GM=[obj("g",gearmesh(.13,1)),obj("g",gearmesh(.09,4)),obj("g",gearmesh(.17,4))]; [hide(o,True) for o in GM]; GEARS=[]
for i in range(34):
    b=int(RNG.integers(3)); x=RNG.uniform(*{R_:(-1.8,-.5),M_:(-.4,.6),F_:(.8,1.9)}[b]); s=RNG.choice([-1,1]); GEARS.append((inst("gg",GM[i%3]),b,V((x,s*RNG.uniform(.56,.66),RNG.uniform(.28,.6))),RNG.choice([-1,1])*RNG.uniform(5,13),1.2+.45*b+RNG.uniform(0,1.0)))
def rod(r,m,cap): K=Mesh(); K.cyl((0,0,.5),r,1,"Z",m,18); K.cyl((0,0,.03),r*1.5,.06,"Z",cap,18); K.cyl((0,0,.97),r*1.25,.05,"Z",cap,18); return K
PC=obj("pc",rod(.042,0,1)); PR=obj("pr",rod(.024,1,2)); hide(PC,True); hide(PR,True); PIS=[]
for b0,p0,b1,p1 in((R_,(-1.0,.34,.62),M_,(-.05,.34,.52)),(R_,(-.8,.52,.25),M_,(.1,.52,.22)),(M_,(.35,.36,.52),F_,(1.15,.36,.62)),(M_,(.3,.55,.2),F_,(1.25,.52,.25)),(R_,(-1.5,.2,.6),M_,(.1,.12,.45)),(M_,(.0,.18,.2),F_,(1.5,.2,.55))):
    for s in(-1,1): PIS.append((inst("pc",PC),inst("pr",PR),b0,V((p0[0],s*p0[1],p0[2])),b1,V((p1[0],s*p1[1],p1[2]))))
SCM=[]
for i in range(4): K=Mesh(); K.box((.5,0,0),(1,1,.10),5 if i<3 else 4,ch=.3); K.box((.5,0,.07),(.7,.18,.08),4); K.cyl((.02,0,-.03),.07,1.04,"Y",1,12); [K.cyl((.85,y,.06),.04,.05,"Z",1,8) for y in(-.35,.35)]; SCM.append(obj("sc",K)); hide(SCM[-1],True)
SCALES=[]
for i in range(84):
    b=i%3; x=RNG.uniform(*{R_:(-1.75,-.6),M_:(-.4,.65),F_:(.85,1.95)}[b]); side=int(RNG.integers(3)); s=RNG.choice([-1,1]); p=V((x,s*.58,RNG.uniform(.25,.55))) if side else V((x,RNG.uniform(-.5,.5),.60 if b!=M_ else .50)); q=(Rt(s*-math.pi/2,"X") if side else I4)@Rt(RNG.choice([0,math.pi/2,math.pi]),"Z"); w=RNG.uniform(.12,.26); SCALES.append((inst("sc",SCM[int(RNG.integers(4))]),b,Tr(p)@q@M.Diagonal((w,w*RNG.uniform(.7,1.3),w*.35,1)),1.5+.4*b+RNG.uniform(0,1.5),RNG.uniform(0,6.3)))
# 차 겉판이 매달리는 뼈대
PB={k:(F_ if P["c"][0]>.95 else M_ if P["c"][0]>-.42 else R_) for k,P in PN.items()}; PB.update(glass=M_,mirrorL=M_,mirrorR=M_,roof=M_)
WAVE0=5.16; ON=6.95
def twave(c): return WAVE0+(2.5-c.x)*.30+.10*max(0,c.z-.5)
# ---------- 배경: 사진을 땅과 먼 벽에 비춘다 ----------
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
# ---------- 카메라 ----------
CUT=[0,1.55,2.95,5.18]; PHOTO=co.matrix_world.copy(); PL=cd.lens
def look(p,q,roll=0):
    f_=(V(q)-V(p)).normalized(); r_=f_.cross(V((0,0,1))).normalized(); u_=r_.cross(f_); return M(((r_.x,u_.x,-f_.x,p[0]),(r_.y,u_.y,-f_.y,p[1]),(r_.z,u_.z,-f_.z,p[2]),(0,0,0,1)))@Rt(math.radians(roll),"Z")
def shake(t,k):
    a=sum(q*math.exp(-(t-h)*9) for h,q in((.80,.4),(1.25,.5),(2.42,.8),(SLAM,2.6),(SLAM+.28,1.0),(6.1,.35),(6.5,.35)) if t>=h); return a*math.sin(t*71+k*2.1)*.5+a*math.sin(t*113+k)*.3+.10*math.sin(t*2.3+k*1.7)
def camera(t):
    i=sum(t>=c for c in CUT)-1; u=(t-CUT[i])/((CUT+[END])[i+1]-CUT[i]); sx,sy,sr=shake(t,0),shake(t,1),shake(t,2)
    if i==0: p=V((2.15,1.05,.30)).lerp(V((1.75,.60,.20)),ez(u)); q=V((.12,-.12,lerp(.25,.42,ez(u)))); l=30; k=.012
    elif i==1: p=V((3.0,1.9,.42)).lerp(V((3.9,1.5,.34)),ez(u)); q=V((-.1,-.05,lerp(.42,1.75,ez(u)))); l=26; k=.03
    elif i==2: p=V((3.25,-.95,.28)).lerp(V((4.35,.75,.34)),ez(min(1,u*1.15))); w=ez(min(1,max(0,(t-4.15)/(SLAM-4.15)))); q=V((-.3,0,lerp(2.0,.66,w))); l=lerp(21,23,u); k=.05
    else: return PHOTO@Tr(sx*.012,sy*.012,0),PL
    return look(p,q,sr*1.1+(4 if i==2 else -3 if i==1 else 0)*(1-u))@Tr(sx*k,sy*k,0),l
def spread(b,x,t):
    w=kf(t,[(2.2,0),(3.4,1),(4.5,1),(SLAM-.05,0,"in")]); return w*{R_:.02+.30*max(0,-x-.75),M_:-.06,F_:.03+.10*max(0,x-1.0)}[b]
# ---------- 자세 ----------
def aim(o,a,b,l=None):
    d=b-a; L=max(.02,d.length) if l is None else l; key(o,Tr(a)@V((0,0,1)).rotation_difference(d).to_matrix().to_4x4()@M.Diagonal((1,1,L,1)))
def shellmesh():
    K=Mesh(); w,h=BL,HB
    K.box((0,0,0),(w,.022,h),5,ch=.2); [K.box((0,.013,z),(w*.94,.008,.012),4) for z in np.linspace(-.15,.15,4)]; [K.box((0,-.03,sz*h*.48),(w,.085,.014),1) for sz in(-1,1)]; [K.box((sx*w*.485,-.03,0),(.014,.085,h),1) for sx in(-1,1)]
    [K.box((x,-.02,z),(.2,.03,.09),0) for x in(-.25,0,.25) for z in(-.13,.0,.13)]; [K.gear((x,-.045,.06),.07,.03,"Y",1) for x in(-.2,.12)]; return K
SHF,SHB=obj("shf",shellmesh()),obj("shb",shellmesh())
def bq(m): return m.to_quaternion()
def pose2(t):
    B3=bones(t); s=kf(t,SCL); th=max(s,.02)
    # 가방 껍데기: 열린 뒤 기계에 올라타 따라간다
    o_=kf(t,[(.36,0),(.80,1,"out")]); ride=ez(seg(t,.95,1.65)); topc=V(bc)+V((0,0,HB/2)); kick=.03*math.exp(-((t-.22)/.05)**2)
    def shell(sd):
        pv=hf(B[0],B[1]) if sd>0 else hf(B[2],B[3]); A=Tr((0,0,kick))@about(pv,M.Rotation(sd*math.pi/2*o_*(1.05 if sd>0 else 1),4,bw)); c=V(bc)-V((0,0,.231))+(bn*-.0); 
        loc=B3[M_ if sd>0 else F_]@Tr(V((.15,0,.62)) if sd>0 else V((1.35,0,.66)))@Rt(math.pi/2 if sd>0 else -math.pi/2,"Z")@Rt(math.pi/2*.0,"X"); la,qa,_=(A@Tr(bc)).decompose(); lb,qb,sb=loc.decompose(); return Tr(la.lerp(lb,ride))@qa.slerp(qb,ride).to_matrix().to_4x4()@Tr(-V(bc))
    f1,b1=shell(1),shell(-1); gone=t>5.55; sw_=t>.80
    for o,A,sd in((SHF,f1,1),(SHB,b1,-1)): key(o,A@Tr(V(bc)-bn*-.0+bn*(.075*sd))@(Rt(math.pi,"Z") if sd>0 else I4)@RB.to_matrix().to_4x4()); hide(o,not sw_ or gone)
    for o in(FRONT,FRONT2): key(o,f1); hide(o,gone or sw_); o.color=(1,min(1,o_),o_,1)
    for o in(BACK,BACK2): key(o,b1); hide(o,gone or sw_); o.color=(1,min(1,o_),o_,1)
    hide(FRONT2,t<.4 or sw_); hide(BACK2,t<.4 or sw_)
    for i,(o,pv,A,a_) in enumerate(((LIN[0],hf(B[0],B[1]),f1,1),(LIN[1],hf(B[2],B[3]),b1,-1))): key(o,A@Tr(pv+V((0,0,HB/2))-bn*.012*a_)@RB.to_matrix().to_4x4()); hide(o,t<.38 or sw_)
    for q,d in HPL: key(q,b1@Tr(bn*d)); q.color=(1,1,min(1,o_),1); hide(q,gone)
    key(BTN,b1@Tr(topc+V((0,0,.004-.006*math.sin(math.pi*seg(t,-.12,.12)))))@RB.to_matrix().to_4x4()); hide(BTN,gone)
    early=t<.40
    for p in PARTS:
        # 작을 때(가방 속)에는 처음부터 뭉쳐 있고, 자기 차례에 경첩으로 펴진다
        e=kf(t,[(p["t0"],0),(p["t0"]+p["d"],1,"b")]); jit=.05*math.sin(t*11+p["a"]*7)*seg(t,1,2)*(1-seg(t,SLAM-.3,SLAM)); c=HV[p["b"]]; g=lerp(.52,1,min(1.05,e))
        key(p["o"],B3[p["b"]]@Tr((c-p["c"])*.62*(1-e)+V((0,math.copysign(spread(p["b"],p["c"].x,t),p["c"].y) if abs(p["c"].y)>.05 else 0,0)))@about(p["e"],Rt(p["a"]*(1-e)+jit*(1-e*.6),p["ax"]))@about(p["c"],M.Scale(g,4))@p["rest"]); hide(p["o"],early)
    for i,(o,b,x0,x1,y,z) in enumerate(RAILS):
        e=kf(t,[(.95+.18*b+.03*i%.1,.25),(1.65+.30*b,1,"b")]); xm=(x0+x1)/2; key(o,B3[b]@Tr(xm,y,z)@M.Diagonal(((x1-x0)*e,1,1,1))); hide(o,early)
    H=[]
    for (o,b,x,sd),(a1,a2) in zip(WH,ARMS):
        out=kf(t,[(1.0,.12),(1.9 if x<0 else 2.2,1,"b")]); g=kf(t,[(1.0,.35),(2.2 if x<0 else 2.6,1,"b")]); sp_=spread(b,x,t); hub=V((x,sd*(lerp(.12,.88,out)+sp_*1.6),.345)); sh=V((x+(-.25 if x>0 else .30),sd*(.30+sp_),.48)); spin=t*3+x
        if x>0:   # 앞바퀴 팔: 치켜들었다가 땅을 내리친다
            sw=kf(t,[(2.2,0),(3.2,120+18*sd,"s"),(3.7,92+20*sd),(4.25,160),(SLAM-.10,0,"in")]); ro=kf(t,[(2.2,0),(3.1,52),(3.7,66),(4.3,28),(SLAM-.12,0,"in")]); A=about(sh,Ry(-sw*.55)@Rt(sd*math.radians(ro),"X")); hub2=A@hub; hub2+=(hub2-sh)*(.55*seg(t,2.6,3.4)*(1-ez(seg(t,4.3,SLAM-.1)))); Rw=Ry(-sw*.55)@Rt(sd*math.radians(ro*1.7),"X"); spin+=9*seg(t,2.4,3.0)*(t-2.4)
        else: hub2=hub; Rw=I4; spin+=2.2*max(0,min(t,3.6)-1.5)
        W_=B3[b]; hw=W_@hub2; 
        if x<0: hw=V((hw.x,hw.y,max(hw.z,.335*g*s)))
        rq=bq(W_).to_matrix().to_4x4() if x>0 else Rt(math.radians(kf(t,RZ)),"Z"); sp=spin*(1-ez(seg(t,SLAM-.5,SLAM)))
        key(o,Tr(hw)@rq@Rw@Rt(sp,"Y")@M.Scale(max(.02,g*s),4)); hide(o,early)
        swv=W_@sh; mid=(swv+hw)/2+(bq(W_)@V((.10 if x>0 else -.1,0,.30)))*s*(.4+.6*out)*(1-.7*ez(seg(t,SLAM-.3,SLAM)))
        for q,a,b_ in((a1,swv,mid),(a2,mid,hw)):
            d=b_-a; key(q,Tr((a+b_)/2)@V((0,0,1)).rotation_difference(d).to_matrix().to_4x4()@M.Diagonal((s*lerp(.5,1,out),s*lerp(.5,1,out),d.length,1))); hide(q,early)
    for o,b,c,w,t0 in GEARS: e=kf(t,[(t0,.35),(t0+.5,1,"b")]); key(o,B3[b]@Tr(V((c.x,c.y*lerp(.4,1,e),c.z)))@Rt(w*t,"Y")@M.Scale(e*(1-.35*seg(t,5.1,5.6)),4)); hide(o,early or t>6.2)
    for a,b_,b0,p0,b1_,p1 in PIS:
        u,v=B3[b0]@p0,B3[b1_]@p1; d=v-u; L=d.length; rq=V((0,0,1)).rotation_difference(d).to_matrix().to_4x4(); hide(a,t<1.2); hide(b_,t<1.2); key(a,Tr(u)@rq@M.Diagonal((s,s,min(L*.62,.62*s),1))); key(b_,Tr(u)@rq@Tr(0,0,L*.25)@M.Diagonal((s,s,L*.75,1)))
    for o,b,m,t0,ph in SCALES:
        e=kf(t,[(t0,0),(t0+.45,1,"b")]); fl=(1.15+.5*math.sin(t*5.2+ph))*(1-ez(seg(t,SLAM-.25,SLAM+.25)))*e+2.6*(1-e); key(o,B3[b]@Tr(0,math.copysign(spread(b,m.translation.x,t),m.translation.y),0)@m@Rt(-fl,"Y")@M.Scale(max(.02,min(1,e)),4)); hide(o,t<t0 or t>6.5)
    for o,tl,mir,sg in OB:
        k=tl["p"]; P=PN[k]; b=PB[k]; c=V(P["c"]*sg)
        if P.get("wheel"): e=seg(t,5.9,6.15); key(o,I4); hide(o,t<5.9); o.color=(1,1-seg(t,5.95,6.4),0,e); continue
        n_=V(P["n"]*sg); u,v=V(P["U"]*sg),V(P["V"]*sg); tc=V(tl["c"]*sg); born=2.35+.35*b*.6+.13*((tl["iu"]*2+tl["iv"]*3+N.index(k))%7); tw=twave(tc)+.03*((tl["iu"]+tl["iv"])%3); e=kf(t,[(born,0),(born+.6,1,"b")]); 
        # 뼈대에 비늘처럼 반쯤 열려 매달려 있다가 앞에서 뒤로 뒤집혀 덮인다
        ax=u if abs(u.y)>.6 else v; ax=ax if abs(ax.y)>.6 else (v if abs(v.x)<.5 else u); ed=(P["cell"][1] if ax is u else P["cell"][0])/2; hd_=n_.cross(ax).normalized(); hd_=hd_ if hd_.x<0 or abs(hd_.x)<.2 else -hd_; pv=tc+hd_*ed; sgn=1 if ax.cross(-hd_).dot(n_)>0 else -1
        f=ez(seg(t,tw,tw+.50)); op=(118+16*math.sin(t*4+born*9))*(1-f)+bounce(t,tw+.5,5,34,11); back=lerp(.20,0,ez(seg(t,tw+.1,tw+.55))); sc=lerp(.05,.78,max(0,e))*(1-f)+f
        key(o,B3[b]@Tr(-n_*back+n_*.10*math.sin(math.pi*f)+V((0,math.copysign(spread(b,tc.x,t),tc.y),0)))@about(pv,M.Rotation(sgn*math.radians(op),4,ax))@about(pv,M.Scale(sc,4))); hide(o,t<born); mv=1-seg(t,tw+.45,tw+.75); g_=1
        if k in("lampL","lampR"): g_=.35+.65*seg(t,ON,ON+.06)
        o.color=(g_,mv,.8*(1-f),1)
    m,l=camera(t); co.matrix_world=m; cd.lens=l
    mp=V((-.6,.95,0)).lerp(V((-2.3,1.6,0)),kf(t,[(1.2,0),(2.7,1)])); dv=m.translation-mp; key(MAN,Tr(mp)@Rt(math.atan2(dv.y,dv.x)+math.pi/2,"Z")); hide(MAN,t<CUT[1])
ALL=[o for o in S.objects if o.type=="MESH" and o not in(PG,PW) and o.name not in [q.name for q in KIT+KS+GM+SCM+[W0,A1,A2,PC,PR]]]
for o in ALL+[co]: o.rotation_mode="QUATERNION"
def fc(o):
    a=o.animation_data.action if o.animation_data else None
    if not a: return []
    try: return a.layers[0].strips[0].channelbags[0].fcurves
    except AttributeError: return a.fcurves
def shot(t,out,blur=True):
    if blur:
        for o in ALL+[co]: o.animation_data_clear()
        i=sum(t>=c for c in CUT); d1=1/60; d1=d1 if sum(t+d1>=c for c in CUT)==i else 0; d0=1/60 if sum(t-1/60>=c for c in CUT)==i else 0; pq={}
        for fr,dt in((0,-d0),(2,d1),(1,0)):
            pose2(t+dt)
            for o in ALL+[co]:
                if o.hide_render: continue
                q=o.rotation_quaternion.copy()
                if o in pq and pq[o].dot(q)<0: q.negate(); o.rotation_quaternion=q
                pq[o]=q; [o.keyframe_insert(c,frame=fr) for c in("location","rotation_quaternion","scale")]
        for o in ALL+[co]:
            for c in fc(o):
                for k in c.keyframe_points: k.interpolation="LINEAR"
        S.frame_set(1); S.render.use_motion_blur=True; S.render.motion_blur_shutter=1.0
    else: pose2(t); S.render.use_motion_blur=False
    S.render.filepath=out; bpy.ops.render.render(write_still=True)
for m_ in(MC,MCU,ME,MEU):
    for q in m_.node_tree.nodes:
        if q.type=="BSDF_PRINCIPLED": q.inputs["Base Color"].default_value=(.30,.31,.33,1); q.inputs["Roughness"].default_value=.3
if __name__=="__main__":
    a,b,w,sp=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); st=int(sys.argv[6]) if len(sys.argv)>6 else 1; d=os.environ.get("OUT","t"); os.makedirs(d,exist_ok=True); setup(w,round(w*16/9),sp,"gpu" in sys.argv); S.render.film_transparent=False; S.cycles.max_bounces=3; S.cycles.transparent_max_bounces=12; S.render.use_persistent_data=True; print("보이는 부품 묶음",len(ALL),flush=True)
    import time
    for fr in range(a,b+1,st):
        o=os.path.join(HERE,d,f"{fr:04d}.png")
        if os.path.exists(o): continue
        q=time.time(); shot(fr/30,o,os.environ.get("BLUR","1")=="1"); print(fr,round(time.time()-q,1),flush=True)

# -*- coding: utf-8 -*-
"""film10 뒤에 exec. 그래픽 용어 12개. 환경변수 OFF="N,B,.." 로 하나씩 끈다
N 무늬 B 요철 R 반짝임 A 틈 그늘 H 하늘 D 부드러운 그림자 W 바닥 반사 S 속비침 P 알갱이 V 빛줄기 (M 움직임 흐림·G 색은 합성에서)"""
OFF=set(os.environ.get("OFF","").split(",")); on=lambda c:c not in OFF; ENV=lambda k,v:float(os.environ.get(k,v))
def nn(nt,t,ins={},**k):
    n=nt.nodes.new(t); [setattr(n,a,b) for a,b in k.items()]
    for i,v in ins.items():
        if isinstance(v,bpy.types.NodeSocket): nt.links.new(v,n.inputs[i])
        else: n.inputs[i].default_value=v
    return n
def rngm(nt,x,a,b,c,d): return nn(nt,"ShaderNodeMapRange",{0:x,1:a,2:b,3:c,4:d}).outputs[0]
def mth(nt,x,y,op="MULTIPLY"): return nn(nt,"ShaderNodeMath",{0:x,1:y},operation=op).outputs[0]
def lum_(im): a=np.empty(len(im.pixels),"f4"); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],-1)[...,:3]; w_=np.sin((np.arange(len(a))+.5)/len(a)*np.pi)[:,None,None]; return float((a*w_).sum()/(w_.sum()*a.shape[1]*3))
# ---- 저녁 사진 ---- 벽(건물·하늘)과 차 사진은 저녁 사진으로, 길은 마른 낮 사진 색에 저녁 빛과 물기를 계산해 입힌다
EVE=os.environ.get("EVE","1")=="1"
def loadn(im,p):
    q=cv2.imread(os.path.join(_H8,p)); h,w=q.shape[:2]
    if tuple(im.size)!=(w,h): im.scale(w,h)
    a=np.ones((h,w,4),"f4"); a[...,:3]=q[::-1,:,::-1]/255.; im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
if EVE:
    for n_ in PW.data.materials[0].node_tree.nodes:
        if n_.type=="TEX_IMAGE": n_.image=n_.image.copy(); loadn(n_.image,"BG_e2.png")   # 하늘을 위로 832줄 더 이어 그린 것
    Y=np.array([v.co for v in PW.data.vertices]); p,_=proj(cam,Y); p=np.nan_to_num(p); vi=np.array([l.vertex_index for l in PW.data.loops]); u=np.stack([(p[vi,0]+.5)/W,np.clip(1-(p[vi,1]+832.5)/(H+832),.002,.998)],1); PW.data.uv_layers[0].data.foreach_set("uv",u.astype(np.float32).ravel())
    fe=cv2.imread(os.path.join(_H8,"F_e.png")); mk=(lab>0).astype(np.uint8); nr=cv2.dilate(mk,k5(17)); bd=((cv2.erode(mk,k5(3))==0)&(nr>0)).astype(np.uint8); te=cv2.inpaint(fe,bd,3,cv2.INPAINT_TELEA); (os.path.exists(os.path.join(_H8,"tex_e.png")) or cv2.imwrite(os.path.join(_H8,"tex_e.png"),te))
    loadn(CAR,"tex_e.png"); loadn(TXU,"texu_e.png")
    for im in(BAGI,BAGH): a=np.empty(len(im.pixels),"f4"); im.pixels.foreach_get(a); a=a.reshape(-1,4); a[:,:3]=a[:,:3]**1.2*np.array([.34,.42,.55]); im.pixels.foreach_set(a.ravel()); im.update()
    # H 하늘: 저녁 사진을 사방으로 이어 붙이고 불빛은 사진보다 몇 배 밝게(HDR)
    ee=os.path.join(_H8,"env_e.exr")
    if not os.path.exists(ee):
        im_=cv2.imread(os.path.join(_H8,"BG_e.png")).astype(np.float32)/255; li=np.where(im_<=.04045,im_/12.92,((im_+.055)/1.055)**2.4); eh,ew_=512,1024
        az=np.linspace(math.pi,-math.pi,ew_,endpoint=False); el=np.linspace(math.pi/2,-math.pi/2,eh); AZ,EL=np.meshgrid(az,el); fx=cam[0]*1000; ya,pi_=cam[4],cam[5]; hw=math.atan(W/2/fx)*.96
        d=(AZ-ya+math.pi)%(2*math.pi)-math.pi; d=np.abs((d+hw)%(4*hw)-2*hw)-hw; X_=W/2-fx*np.tan(d); e2=np.clip(EL-pi_,-.55,math.atan(H/2/fx)*.97); Y_=H/2-fx*np.tan(e2)/np.cos(d)
        E_=cv2.remap(li,X_.astype(np.float32),np.clip(Y_,2,H-3).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); lum=E_.max(2,keepdims=True); E_=E_*(1+5*np.clip((lum-.45)/.4,0,1))
        up_=np.clip((EL-.5)/.5,0,1)[...,None]; E_=E_*(1-up_)+up_*np.array([.20,.12,.055]); g=np.clip((-EL-.12)/.2,0,1)[...,None]; E_=E_*(1-g)+g*np.array([.03,.02,.015]); E_=cv2.GaussianBlur(E_.astype(np.float32),(0,0),1.2)
        I=bpy.data.images.new("env_e",ew_,eh,float_buffer=True); I.colorspace_settings.name="Non-Color"; a=np.ones((eh,ew_,4),np.float32); a[...,:3]=E_[::-1,:,::-1]; I.pixels.foreach_set(a.ravel()); I.filepath_raw=ee; I.file_format="OPEN_EXR"; I.save()
    sk=bpy.data.images.load(ee); sk.colorspace_settings.name="Non-Color"; ht=nn(wn,"ShaderNodeTexEnvironment"); ht.image=sk; hs_=nn(wn,"ShaderNodeVectorMath",{0:ht.outputs[0],3:ENV("EXPO",1.7)},operation="SCALE").outputs[0]
    fl_=nn(wn,"ShaderNodeRGB").outputs[0]; q_=[float((lambda a:a.mean())(np.array(sk.pixels[c::4])))*ENV("EXPO",1.7) for c in(0,1,2)]; fl_.default_value=(sum(q_)/3,)*3+(1,)
    for i_ in(6,7): wn.links.new(hs_ if on("H") else fl_,mxw.inputs[i_])
# ---- D 부드러운 그림자: 건물 안에서 나오는 넓은 주황빛 ----
sl=bpy.data.lights.new("sun12","SUN"); sl.color=(1,.58,.26); so=bpy.data.objects.new("sun12",sl); LK(so); dv=(-fh+rh*ENV("SIDE",-.75)).normalized(); so.matrix_world=Tr(0,0,8)@Rt(math.atan2(-dv.x,dv.y),"Z")@Rt(math.radians(ENV("SELEV",62)),"X"); sl.energy=ENV("SUNE",5); sl.angle=math.radians(16 if on("D") else 0); so.visible_glossy=False; PW.visible_shadow=False
# ---- W 젖은 도로 ----
pm=PG.data.materials[0]; pn=pm.node_tree; pb=pn.nodes["Principled BSDF"]; pc=pb.inputs["Base Color"].links[0].from_socket
if EVE:
    for k_ in pn.nodes:
        if k_.type=="HUE_SAT": k_.inputs["Value"].default_value=.62
if on("W"):
    geo=nn(pn,"ShaderNodeNewGeometry"); zn=nn(pn,"ShaderNodeTexNoise",{"Vector":geo.outputs["Position"],"Scale":.62,"Detail":5}); wet=rngm(pn,zn.outputs[0],.36,.50,0,1) if on("Z") else nn(pn,"ShaderNodeValue").outputs[0]; fine=nn(pn,"ShaderNodeTexNoise",{"Vector":geo.outputs["Position"],"Scale":90}); wr_=mth(pn,rngm(pn,wet,0,1,.22,.03),rngm(pn,fine.outputs[0],.3,.7,.8,1.2)); dk=nn(pn,"ShaderNodeMix",{0:rngm(pn,wet,0,1,.35,1),6:pc,7:(.30,.31,.34,1)},data_type="RGBA",blend_type="MULTIPLY").outputs[2]
    pn.links.new(wr_,pb.inputs["Roughness"]); pn.links.new(dk,pb.inputs["Base Color"]); pb.inputs["Specular IOR Level"].default_value=.75
    bmp=nn(pn,"ShaderNodeBump",{"Height":mth(pn,fine.outputs[0],rngm(pn,wet,0,1,1,.05)),"Strength":.35,"Distance":.004}); pn.links.new(bmp.outputs[0],pb.inputs["Normal"])
# ---- N B R A : 흙탕물 자국, 물방울, 젖은 반짝임, 틈 그늘 ----
MUDK=dict(pnt=0.)          # 문·겉판은 완성된 차처럼 깨끗하게(흙이 많으면 고물 문짝처럼 보인다)
SKIP=("cy","og","rd","wv","hl","glz","led"); MS=set()
for m in list(bpy.data.materials):
    nt=m.node_tree
    if not nt or m is pm or m.name.split(".")[0] in SKIP: continue
    for b in [n for n in nt.nodes if n.type=="BSDF_PRINCIPLED" and n.inputs["Roughness"].links and n.inputs["Base Color"].links]:
        MS.add(m.name); P=nn(nt,"ShaderNodeTexCoord").outputs["Object"]; n1=nn(nt,"ShaderNodeTexNoise",{"Vector":P,"Scale":7.,"Detail":9.,"Roughness":.68}); c=b.inputs["Base Color"].links[0].from_socket
        if on("N"):
            gf=rngm(nt,n1.outputs[0],.50,.66,0,ENV("MUD",.80)*MUDK.get(m.name.split(".")[0],1.)); c=nn(nt,"ShaderNodeMix",{0:gf,6:c,7:(.105,.082,.060,1)},data_type="RGBA").outputs[2]; me_=b.inputs["Metallic"]; m0=me_.links[0].from_socket if me_.links else me_.default_value; nt.links.new(mth(nt,m0,mth(nt,1.,gf,"SUBTRACT")),me_)
        if on("A"): ao=nn(nt,"ShaderNodeAmbientOcclusion",{"Distance":.30},samples=6); c=nn(nt,"ShaderNodeMix",{0:1.,6:c,7:mth(nt,ao.outputs["AO"],2.4,"POWER")},data_type="RGBA",blend_type="MULTIPLY").outputs[2]
        nt.links.new(c,b.inputs["Base Color"]); wt=rngm(nt,nn(nt,"ShaderNodeTexNoise",{"Vector":P,"Scale":11.,"Detail":6.}).outputs[0],*((.10,.90,.72,1.) if m.name.split(".")[0]=="pnt" else (.44,.56,0,1)))
        if not on("Z"): wt=nn(nt,"ShaderNodeValue").outputs[0]; wt.default_value=.5
        r0=b.inputs["Roughness"].links[0].from_socket
        if on("R"): nt.links.new(mth(nt,mth(nt,mth(nt,r0,.35),rngm(nt,wt,0,1,.62,.0),"ADD"),rngm(nt,wt,0,1,1.,.22)),b.inputs["Roughness"])
        else: [nt.links.remove(q) for q in list(b.inputs["Roughness"].links)]; b.inputs["Roughness"].default_value=.5
        nl=b.inputs["Normal"]
        if on("B"):
            v=nn(nt,"ShaderNodeTexVoronoi",{"Vector":P,"Scale":ENV("DROP",95)}); ins={"Height":mth(nt,mth(nt,rngm(nt,v.outputs[0],.14,.36,1,0),wt),mth(nt,n1.outputs[0],1.2),"ADD"),"Strength":.9,"Distance":.006}
            if nl.links: ins["Normal"]=nl.links[0].from_socket
            nt.links.new(nn(nt,"ShaderNodeBump",ins).outputs[0],nl)
        else: [nt.links.remove(q) for q in list(nl.links)]
# ---- S 속비침: 캐리어 모서리를 우윳빛 수지로, 안에 작은 빛 ----
SSL=[]
if on("S"):
    ct_=CNR.node_tree; o_=[n for n in ct_.nodes if n.type=="OUTPUT_MATERIAL"][0]; cs=nn(ct_,"ShaderNodeBsdfPrincipled",{"Base Color":(.40,.72,.82,1),"Roughness":.32,"Subsurface Weight":1.,"Subsurface Radius":(.20,.8,1.),"Subsurface Scale":.075,"Coat Weight":.5}); ct_.links.new(cs.outputs[0],o_.inputs[0])
    for q_ in COR8: l_=bpy.data.lights.new("sss","POINT"); l_.color=(.22,.80,1); l_.shadow_soft_size=.015; x_=bpy.data.objects.new("sss",l_); LK(x_); x_.parent=q_[0]; x_.visible_glossy=False; SSL.append(x_)
# ---- P 알갱이: 바퀴·부품이 젖은 바닥을 칠 때 물 튐 ----
gq=np.random.default_rng(21); DROPM=pbr("drop",(.55,.60,.68),0,.08); dme=bpy.data.meshes.new("chip"); K=Mesh(); K.box((0,0,0),(1,1,1),0,ch=.42); dme.from_pydata(np.concatenate(K.v).tolist(),[],K.f); dme.materials.append(DROPM)
def splash(t0,x,y,n=130,g=1.15):
    for k in range(n): a=float(gq.uniform(0,6.28)); s=float(gq.uniform(.8,3.0))*g; o=bpy.data.objects.new("chip",dme); LK(o); CHIP.append((o,t0+float(gq.uniform(0,.05)),V((x+math.cos(a)*.16,y+math.sin(a)*.16,.02)),V((math.cos(a)*s,math.sin(a)*s,float(gq.uniform(1.0,3.4))*g)),float(gq.uniform(.004,.024)),float(gq.uniform(2,9))))
    for k in range(9): a=float(gq.uniform(0,6.28)); puff(t0+float(gq.uniform(0,.05)),(x+math.cos(a)*.15,y+math.sin(a)*.12,.07),V((math.cos(a),math.sin(a),float(gq.uniform(.25,.7))))*float(gq.uniform(.9,2.1))*g,.10,float(gq.uniform(.45,.9)),float(gq.uniform(.35,.7)),float(gq.uniform(.35,.6)),(.80,.84,.95),k)
if on("P"):
    splash(2.12,C0.x,C0.y,60,.9)
    for x_ in(1.35,-1.35):
        for y_ in(.95,-.95): splash(4.30,x_,y_)
        splash(8.18,x_*1.0,.95,40,.7); splash(8.18,x_,-.95,40,.7)
# ---- V 빛줄기 ----
VO_=[]
def volm(nm,den):
    m=bpy.data.materials.new(nm); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); t=nn(n,"ShaderNodeTexCoord").outputs["Object"]; v=nn(n,"ShaderNodeVolumeScatter",{"Density":den(n,t),"Anisotropy":.4,"Color":(.85,.93,1,1)}); n.links.new(v.outputs[0],nn(n,"ShaderNodeOutputMaterial").inputs["Volume"]); return m
if on("V"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12); ST=bpy.context.object; ST.name="vol"; ST.data.materials.append(volm("steam",lambda n,t:mth(n,rngm(n,nn(n,"ShaderNodeTexNoise",{"Vector":t,"Scale":2.4,"Detail":6}).outputs[0],.42,.66,0,ENV("STEAM",.13)),rngm(n,nn(n,"ShaderNodeVectorMath",{0:t},operation="LENGTH").outputs["Value"],.2,1,1,0)))); ST.scale=(1.35,1.35,1.0); ST.location=(C0.x,C0.y,.62)
    def beam_(n,t):
        s=nn(n,"ShaderNodeSeparateXYZ",{0:t}); z=mth(n,s.outputs[2],-1.); r=mth(n,mth(n,mth(n,s.outputs[0],s.outputs[0]),mth(n,s.outputs[1],s.outputs[1]),"ADD"),.5,"POWER"); fr=rngm(n,mth(n,r,mth(n,mth(n,z,.13),.05,"ADD"),"DIVIDE"),0,.95,1,0); return mth(n,mth(n,mth(n,fr,fr),mth(n,rngm(n,z,0,3.8,1,0),mth(n,mth(n,z,z),.12,"ADD"),"DIVIDE")),ENV("BEAM",.30))
    bmm=bpy.data.materials.new("beam"); bmm.use_nodes=True; bn=bmm.node_tree; bn.nodes.clear(); em=nn(bn,"ShaderNodeEmission",{0:(.80,.90,1,1),1:beam_(bn,nn(bn,"ShaderNodeTexCoord").outputs["Object"])}); bn.links.new(em.outputs[0],nn(bn,"ShaderNodeOutputMaterial").inputs["Volume"]); BM=[]   # 안개가 아니라 빛만 더한다
    HP=[]                                                  # 사진 속 전조등의 실제 자리
    pose9(560,11); bpy.context.view_layer.update()
    for nm in("lampL","lampR"):
        for o in bpy.data.objects:
            if o.name.startswith(nm): q=[o.matrix_world@V(v.co) for v in o.data.vertices]; HP.append(sum(q,V())/len(q)); break
    print("전조등 자리",[tuple(round(x,2) for x in p) for p in HP],"원래",[tuple(round(x,2) for x in o.matrix_world.translation) for _,o,_ in HLL])
    for (l,o,y) in HLL:
        N=24; L4=3.8; me=bpy.data.meshes.new("beam"); me.from_pydata([(math.cos(a)*(.05+.13*z),math.sin(a)*(.05+.13*z),-z) for z in(.02,L4) for a in np.linspace(0,2*math.pi,N,endpoint=False)],[],[(N+i,N+(i+1)%N,(i+1)%N,i) for i in range(N)]+[tuple(range(N)),tuple(range(N,2*N))[::-1]]); b=bpy.data.objects.new("vol",me); LK(b); me.materials.append(bmm); BM.append((b,o,l,min(HP,key=lambda p:abs(p.y-o.matrix_world.translation.y)) if HP else None))
S.cycles.volume_bounces=1; S.cycles.volume_step_rate=2. if hasattr(S.cycles,"volume_step_rate") else 1.
_p13=pose9
def pose9(f,cut):
    _p13(f,cut); SPL.hide_render=SPL.hide_render or f>=411; t_=[o for o in SSL]; [setattr(o,"hide_render",f>=112) for o in t_]
    for o in SSL: o.data.energy=.55*min(1,max(0,(f-40)/12))
    if on("V"):
        ST.hide_render=not 50<f<122; u=min(1,max(0,(f-50)/14))*min(1,max(0,(122-f)/26)); ST.scale=(1.35*(.55+.45*u),1.35*(.55+.45*u),1.0*(.5+.5*u)); ST.location.z=ST.scale.z+.03      # 땅과 겹치면 둥근 경계가 생긴다
        for b,o,l,p in BM:
            v_=f>=486 and l.energy>0; b.hide_render=not v_
            if v_: M_=o.matrix_world.copy() if p is None else Tr(p)@o.matrix_world.to_quaternion().to_matrix().to_4x4(); o.matrix_world=M_; q_=M_.to_quaternion()@V((0,0,-1)); q_.z=.02; b.matrix_world=Tr(M_.translation)@q_.to_track_quat("-Z","Y").to_matrix().to_4x4(); l.energy=max(l.energy,160); l.spot_blend=1.; l.shadow_soft_size=.12
        if f<112: NL.energy*=ENV("NLK",10)
    IBX.hide_render=f<int(ENV("IBF",486))
    if f>=521: [setattr(o[0],"hide_render",True) for o in CHIP]        # 다 튄 물방울이 바닥 위에 남아 떠 보이지 않게
    if f>=411: [setattr(o,"hide_render",True) for o in bpy.data.objects if o.name.split(".")[0]=="pf"]    # 보닛 위에 멈춰 남는 흰 김 덩어리
    if not on("P"): [setattr(o,"hide_render",True) for o in bpy.data.objects if o.name.split(".")[0] in("pf","spk","chip")]
print("재질",len(MS),flush=True)
# 바닥에 비치면 안 되는 것: 차 밑 금색·구리색 앞날개, 화면 밖 보조 불빛
SPB=pbr("splblack",(.012,.012,.014),0,.55)
for o in bpy.data.objects:
    if o.name.split(".")[0]=="spl":
        for i in range(len(o.data.materials)): o.data.materials[i]=SPB
for o,_ in HL: o.visible_glossy=False
for _,o,_ in HLL: o.visible_glossy=False

# 앞 범퍼와 보닛 사이 틈으로 뒤쪽 노을이 새지 않게 차 안쪽을 검은 상자로 막는다(마지막 컷)
q_=[(x,y,z) for x in(.7,ENV("BXX",1.95)) for y in(-.72,.72) for z in(.28,ENV("BXZ",.60))]; me_=bpy.data.meshes.new("ibx"); me_.from_pydata(q_,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); IBX=bpy.data.objects.new("ibx",me_); LK(IBX); me_.materials.append(SPB)
IB2=IBX.copy(); IB2.data=IBX.data.copy(); LK(IB2)
for v in IB2.data.vertices: v.co=(1.45 if v.co.x<1 else ENV("B2X",1.80), v.co.y/.72*ENV("B2Y",.86), .30 if v.co.z<.4 else ENV("B2Z",.52))
_p14=pose9
TRY=IBX.copy(); TRY.data=IBX.data.copy(); LK(TRY)         # 차 밑: 바닥 가까이 내려온 검은 밑판(차 밑으로 노을과 부품이 들여다보이지 않게)
for v in TRY.data.vertices: v.co=(-1.75 if v.co.x<1 else ENV("TRX",1.72), v.co.y/.72*ENV("TRY",.74), ENV("TRZ",.13) if v.co.z<.4 else .34)
TYS=[]                                                    # 앞바퀴 자리: 범퍼 밑 옆으로 바퀴 대신 노을이 보이지 않게 검은 고무 바퀴를 세운다
for y_ in(ENV("TYY",.86),-ENV("TYY",.86)):
    me=bpy.data.meshes.new("tys"); N=72; pr=[(.335,-.125),(.343,-.10),(.345,0),(.343,.10),(.335,.125)]; me.from_pydata([(math.cos(a)*r,yy,math.sin(a)*r) for r,yy in pr for a in np.linspace(0,2*math.pi,N,endpoint=False)],[],[(k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i) for k in range(4) for i in range(N)]+[tuple(range(N)),tuple(range(4*N,5*N))[::-1]]); o=bpy.data.objects.new("tys",me); LK(o); o.location=(ENV("TYX",1.30),y_,.345); me.materials.append(SPB); TYS.append(o)
def pose9(f,cut): _p14(f,cut); IB2.hide_render=f<int(ENV("IBF",486)); TRY.hide_render=f<486; [setattr(o,'hide_render',f<486) for o in TYS]; [setattr(o[0],"hide_render",True) for o in CHIP]; [setattr(q[0],"hide_render",True) for q in BM]
# 부품이 한 장 만에 번쩍 나타나지 않게: 붙는 자리에서부터 접힌 것이 펴지듯 자라 나온다(크기에 따라 3~9장)
_FR=[(f,max(j for j in range(len(CN)) if f>=F0[j])) for f in range(F0[2],F0[8])]; _TT=[(f,tau(f,c)+1e-6) for f,c in _FR]; GROW={}
for o_,fn_ in PARTS:
    f1=next((f for f,t_ in _TT if fn_(t_) is not None),None)
    if f1 is None or f1>=283: continue
    b_=np.array([list(c) for c in o_.bound_box]); lo,hi=b_.min(0),b_.max(0); a_=(lo+hi)/2; n_=o_.name.split(".")[0]; ax_=(1,1,1); N_=float(np.clip(round(3+10*np.linalg.norm(hi-lo)),3,9))
    if n_=="blk": a_=np.array([hi[0],0,lo[2]])
    elif n_=="gbx": a_[0]=hi[0]
    elif n_ in("hed","sta","stb7","dash"): a_[2]=lo[2]
    elif n_=="exh": a_[1]=lo[1] if abs(lo[1])<abs(hi[1]) else hi[1]
    elif n_=="flr": a_[1]=lo[1] if abs(lo[1])<abs(hi[1]) else hi[1]; ax_=(0,1,0)
    elif n_ in("dsc","rim","nut","hub7","sub"): a_=np.zeros(3)
    elif n_=="arm": a_=np.zeros(3)
    if n_ in("leg","spn"): continue                      # 이미 다른 부품 속에서 밀려 나온다
    GROW[o_.name]=(o_,f1,N_,V(tuple(a_)),ax_)
_p16=pose9
def pose9(f,cut):
    _p16(f,cut)
    for o,f1,N_,a_,ax_ in GROW.values():
        if o.hide_render or f>=f1-1+N_ : continue
        u=min(1,max(0,(f-f1+1)/N_)); s=max(.02,u*u*(3-2*u)); o.matrix_world=o.matrix_world@Tr(*a_)@M.Diagonal(tuple(s if q else 1 for q in ax_)+(1,))@Tr(*(-a_))
# 시험18: 김 조각이 땅에 곧게 잘려 보이지 않게 땅 가까이에서 서서히 옅어지고, 새 기계 뭉치가 젖은 길에 검은 네모로 비치지 않게 한다
PFH=[]
for m in SMM:
    n=m.node_tree; L_=n.links; ml=next(l.from_node for l in L_ if l.to_node.type=="MIX_SHADER" and l.to_socket==l.to_node.inputs[0]); mx=next(x for x in n.nodes if x.type=="MIX_SHADER")
    ge=n.nodes.new("ShaderNodeNewGeometry"); sp=n.nodes.new("ShaderNodeSeparateXYZ"); mr=n.nodes.new("ShaderNodeMapRange"); mr.interpolation_type="SMOOTHSTEP"; mr.inputs["From Min"].default_value=-.01; L_.new(ge.outputs["Position"],sp.inputs[0]); L_.new(sp.outputs[2],mr.inputs[0]); m2=n.nodes.new("ShaderNodeMath"); m2.operation="MULTIPLY"; L_.new(ml.outputs[0],m2.inputs[0]); L_.new(mr.outputs[0],m2.inputs[1]); L_.new(m2.outputs[0],mx.inputs[0]); PFH.append(mr)
_p17=pose9; HUB7=[o for o in bpy.data.objects if o.name.split(".")[0]=="hub7"]
def pose9(f,cut):
    _p17(f,cut); h=.004+.40*min(1,max(0,(f-77)/5))
    for mr in PFH: mr.inputs["From Max"].default_value=h if f<124 else .004
    for o in HUB7: o.visible_shadow=not 78<=f<=106      # 안쪽 조명이 커지는 뭉치 속에 갇혀 한 장 만에 꺼지지 않게 하고, 대신 조명을 천천히 줄인다
    if 78<=f<=106: u=min(1,max(0,(f-84)/22)); FL_.energy*=1-u*u*(3-2*u)
    if 197<=f<=201:                                       # 먼지·물안개는 바퀴가 땅에 닿는 200장부터 서서히
        for q in PUF:
            if abs(q[1]-T_LAND)<.09: q[0].color[3]*=min(1,max(0,(f-199)/3))
        for o in bpy.data.objects:
            if o.name.split(".")[0] in("spk","chip"): o.hide_render=True
            if f<200 and o.name.split(".")[0].startswith("pf"): o.hide_render=True      # 199장에 김 덩어리 하나가 먼저 나오던 것
    if 97<=f<=102 or 206<=f<=211:                                        # 받침 다리: 한 장 만에 서 있지 않고 뼈대 밑에서 아래로 뻗어 내려오고, 바퀴가 닿은 뒤에는 다시 접혀 올라간다
        u=min(1,max(.04,((f-96) if f<150 else (212-f))/6.5)); u=u*u*(3-2*u)
        for o in LEG7:
            if not o.hide_render: top=max(c[2] for c in o.bound_box); o.matrix_world=o.matrix_world@Tr(0,0,top)@M.Diagonal((.55+.45*u,.55+.45*u,max(.03,u),1))@Tr(0,0,-top)
LEG7=[o for o in bpy.data.objects if o.name.split(".")[0]=="leg"]
NSL=5
def slats():
    L=LS["roof"]; u,v=L["u"],L["v"]; hd=(v>-.10)&(u<.375); us=np.linspace(-.66,.36,22); fv=np.array([np.percentile(v[hd&(abs(u-x)<.05)],3) if (hd&(abs(u-x)<.05)).any() else np.nan for x in us]); g=~np.isnan(fv); fv=np.interp(us,us[g],fv[g]); pf=np.polyfit(us,fv,6); r=[]
    for k in range(NSL):
        y0,y1=k/NSL-(.035 if k else 0),(k+1)/NSL
        f=lambda x,y,y0=y0,y1=y1:(lambda U:(U,(lambda a:a+(.56-a)*(y0+(y1-y0)*y))(np.polyval(pf,U))))(-.68+1.05*x)
        o=shell7(f,.004+(.0006*k),.022,40,8,False)[0]; o.name="zzr%d"%k; o.hide_render=True; r.append(o)
    return r
SLT=slats(); _pc=np.array([list(v.co) for v in CLR[1].data.vertices]); _sc=[np.array([list(v.co) for v in o.data.vertices]) for o in SLT]
_a=_pc[_pc[:,2]<np.percentile(_pc[:,2],4)].mean(0); _b=_pc[_pc[:,2]>np.percentile(_pc[:,2],96)].mean(0); PAX=(_b-_a); PLEN=float(np.linalg.norm(PAX)); PAX/=PLEN
_pv=_pc.astype('f8'); _pt=((_pv-_a)@PAX/PLEN).clip(0,1); _pt=_pt*_pt*(3-2*_pt)*.3+_pt*.7
_h0=_sc[0]; _hl=_h0[_h0[:,1]<_h0[:,1].min()+.03]; _hl=_hl.mean(0); _fv=_pv*[1,-1,1]; _fd=_hl-_b*[1,-1,1]
_fv=_fv+np.outer(_pt,_fd)
def farpil():
    me=CLR[1].data.copy(); me.vertices.foreach_set("co",(_pc*[1,-1,1]).astype('f4').ravel()); me.flip_normals(); me.update(); o=bpy.data.objects.new("zzp",me); S.collection.objects.link(o); o.rotation_mode=CLR[1].rotation_mode; o.hide_render=True; return o
FPL=farpil(); [ALL.append(o) for o in SLT+[FPL] if o not in ALL]
def setv(o,v): o.data.vertices.foreach_set("co",v.astype('f4').ravel()); o.data.update()
def roof19(x):
    u=ez(min(1,max(0,(x-.5)/19.5))); s=(1-u)*(PLEN*.95); b=-.17*(1-ez(min(1,max(0,(x-.5)/11)))) if x<37 else -.006*math.exp(-(x-37)*.45)*math.cos((x-37)*1.1); up=.012*(1-min(1,max(0,(x-35)/2)))
    return Tr(-PAX[0]*s,0,-PAX[2]*s)@Tr(0,0,up+b),s,[sum(1-ez(min(1,max(0,(x-16.5-(j-1)*4.2)/6.8))) for j in range(1,k+1)) for k in range(NSL)]
_p18=pose9
def pose9(f,cut):
    _p18(f,cut); [hide(o,True) for o in SLT+[FPL]]
    if cut!=8: return
    x=f-F0[8]; A,s,Q=roof19(x); [hide(o,True) for o in RARM]; h=x<.7
    hide(CLR[0],True); key(CLR[0],A)
    D=np.outer(1-_pt,np.array(A.to_translation()))
    for o,w in((CLR[1],_pv-D),(FPL,_fv-D)): hide(o,h); setv(o,w); key(o,A)
    for k,(o,q) in enumerate(zip(SLT,Q)):
        p=max(0,k-q); i0=min(int(p),NSL-2); w=_sc[i0]+(_sc[i0+1]-_sc[i0])*(p-i0); setv(o,w-np.array([0,0,.011*q])); hide(o,h); key(o,A)

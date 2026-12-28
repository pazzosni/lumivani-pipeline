ENVS=.66
"""실사 질감: 모서리 닳음, 긁힘, 기름때, 주변 풍경 반사. film7.py 가 exec 로 불러 쓴다"""
def N_(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
def real(m,kind,col,met,rough,dirt=.6,wear=.5,edge=(.62,.61,.59),bev=.0028):
    """kind: brushed 결 있는 금속 / cast 주물 / paint 도장 / rubber 고무 / leather 가죽 / carbon 탄소섬유 / anod 산화피막 / plastic"""
    nt=m.node_tree; nt.nodes.clear(); L=nt.links.new; out=N_(nt,"ShaderNodeOutputMaterial"); b=N_(nt,"ShaderNodeBsdfPrincipled"); L(b.outputs[0],out.inputs[0]); tc=N_(nt,"ShaderNodeTexCoord"); oi=N_(nt,"ShaderNodeObjectInfo")
    off=N_(nt,"ShaderNodeVectorMath",operation="ADD"); L(tc.outputs["Object"],off.inputs[0]); sc=N_(nt,"ShaderNodeMath",operation="MULTIPLY"); sc.inputs[1].default_value=37; L(oi.outputs["Random"],sc.inputs[0]); L(sc.outputs[0],off.inputs[1]); P=off.outputs[0]
    def noise(s,d=4,r=.55,vec=None): n=N_(nt,"ShaderNodeTexNoise"); n.inputs["Scale"].default_value=s; n.inputs["Detail"].default_value=d; n.inputs["Roughness"].default_value=r; L(vec or P,n.inputs["Vector"]); return n.outputs[0]
    def mp(x,a,b_,c,d): n=N_(nt,"ShaderNodeMapRange"); [setattr(n.inputs[i],"default_value",v) for i,v in((1,a),(2,b_),(3,c),(4,d))]; L(x,n.inputs[0]); return n.outputs[0]
    def mth(op,x,y): 
        n=N_(nt,"ShaderNodeMath",operation=op)
        for i,v in enumerate((x,y)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L(v,n.inputs[i])
        return n.outputs[0]
    def mix(f,c1,c2,mode="MIX"):
        n=N_(nt,"ShaderNodeMix",data_type="RGBA",blend_type=mode); 
        for i,v in((0,f),(6,c1),(7,c2)):
            if isinstance(v,tuple): n.inputs[i].default_value=(*v,1)[:4]
            elif isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L(v,n.inputs[i])
        return n.outputs[2]
    big=noise(6,5,.6); fine=noise(90,3); st=N_(nt,"ShaderNodeMapping"); st.inputs["Scale"].default_value=(9,420,420); L(P,st.inputs[0]); br=noise(1,2,.5,st.outputs[0])
    s2=N_(nt,"ShaderNodeMapping"); s2.inputs["Rotation"].default_value=(.5,.9,.7); s2.inputs["Scale"].default_value=(5,260,60); L(P,s2.inputs[0]); scr=mp(noise(1,1,.4,s2.outputs[0]),.69,.74,0,1)         # 드문드문 난 긁힘
    bv=N_(nt,"ShaderNodeBevel"); bv.samples=4; bv.inputs[0].default_value=bev; ge=N_(nt,"ShaderNodeNewGeometry"); dt=N_(nt,"ShaderNodeVectorMath",operation="DOT_PRODUCT"); L(bv.outputs[0],dt.inputs[0]); L(ge.outputs["Normal"],dt.inputs[1]); ed=mp(dt.outputs["Value"],.995,.90,0,1); ew=mth("MULTIPLY",ed,mp(noise(38,4,.7),.42,.62,0,1)); ew=mth("MULTIPLY",ew,wear)
    ao=N_(nt,"ShaderNodeAmbientOcclusion"); ao.samples=4; ao.inputs["Distance"].default_value=.05; cr=mp(ao.outputs["AO"],.25,.85,1,0); gm=mth("MULTIPLY",cr,mp(big,.30,.62,.35,1)); spot=mp(noise(17,6,.68),.56,.72,0,.55); gr=mth("MULTIPLY",mth("MAXIMUM",gm,spot),dirt)
    va=mp(big,.3,.7,.80,1.18); vr=mp(oi.outputs["Random"],0,1,.90,1.08); cv=N_(nt,"ShaderNodeCombineColor"); q=mth("MULTIPLY",va,vr); [L(q,cv.inputs[i]) for i in range(3)]
    c=mix(1.,col,cv.outputs[0],"MULTIPLY"); ro=mth("ADD",mp(big,.3,.7,-.07,.10),mth("ADD",mp(fine,.3,.7,-.04,.05),rough)); hgt=None; bs,bd=.25,.0006
    if kind=="brushed": ro=mth("ADD",ro,mp(br,.3,.7,-.09,.12)); hgt=br; bs=.22; bd=.0004; b.inputs["Anisotropic"].default_value=.55
    elif kind=="cast": hgt=noise(230,3,.6); bs=.55; bd=.0009
    elif kind in("paint","anod"): hgt=noise(160,2); bs=.05; bd=.0004
    elif kind=="plastic": hgt=noise(420,2); bs=.35; bd=.0004
    elif kind=="rubber": hgt=noise(300,4,.7); bs=.5; bd=.0008; c=mix(mp(noise(22,6,.7),.45,.75,0,.55),c,(.115,.100,.082))
    elif kind=="leather":
        v=N_(nt,"ShaderNodeTexVoronoi"); v.feature="DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value=210; L(P,v.inputs["Vector"]); hgt=mp(v.outputs[0],0,.25,0,1); bs=.6; bd=.0010; ro=mth("ADD",ro,mp(hgt,0,1,.12,-.05)); c=mix(mp(hgt,0,.6,.45,0),c,(.03,.012,.006))
    elif kind=="carbon":
        # 능직: 45도로 엇갈리는 실 다발
        sx=N_(nt,"ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sx.inputs[0]); f=230.; a=mth("ADD",mth("ADD",sx.outputs[0],mth("MULTIPLY",sx.outputs[2],.73)),0); e=mth("ADD",sx.outputs[1],mth("MULTIPLY",sx.outputs[2],.68)); tw=mth("FRACT",mth("DIVIDE",mth("ADD",mth("FLOOR",mth("MULTIPLY",a,f),0),mth("FLOOR",mth("MULTIPLY",e,f),0)),4),0); w=mth("GREATER_THAN",tw,.49); c=mix(w,(col[0]*.55,col[1]*.55,col[2]*.58),(col[0]*1.7,col[1]*1.7,col[2]*1.75)); ro=mth("ADD",mth("MULTIPLY",w,.16),rough); hgt=w; bs=.10; bd=.0003
    if hgt is not None:
        bu=N_(nt,"ShaderNodeBump"); bu.inputs["Strength"].default_value=bs; bu.inputs["Distance"].default_value=bd; L(hgt,bu.inputs["Height"]); L(bv.outputs[0],bu.inputs["Normal"]); L(bu.outputs[0],b.inputs["Normal"])
    me_=met
    if kind in("paint","carbon","anod"): b.inputs["Coat Weight"].default_value={"paint":.9,"carbon":.75,"anod":.15}[kind]; b.inputs["Coat Roughness"].default_value=.06
    if kind not in("rubber","leather"):
        c=mix(ew,c,edge); me_=mth("MAXIMUM",met,mth("MULTIPLY",ew,1)); ro=mth("ADD",ro,mth("MULTIPLY",scr,-.10 if met>.5 else .18)); c=mix(mth("MULTIPLY",scr,.35*wear),c,edge)
    c=mix(gr,c,(.020,.016,.012)); ro=mth("ADD",ro,mth("MULTIPLY",gr,.38)); me_=mth("MULTIPLY",me_,mth("SUBTRACT",1,mth("MULTIPLY",gr,.75)))
    ro=mth("MINIMUM",mth("MAXIMUM",ro,.05),1); L(c,b.inputs["Base Color"]); L(ro,b.inputs["Roughness"]); L(me_,b.inputs["Metallic"]); return m
real(ALU,"brushed",(.56,.565,.575),1,.27,.55,.3); real(TITAN,"brushed",(.30,.29,.275),1,.30,.55,.6); real(STEEL[1],"cast",(.085,.087,.090),.85,.46,.7,.8); real(STEEL[0],"brushed",(.40,.41,.42),1,.28,.6,.3); real(STEEL[2],"cast",(.040,.041,.044),.7,.52,.7,.7)
real(COPPER,"brushed",(.56,.25,.13),1,.27,.75,.3,(.80,.45,.28)); real(GOLD,"brushed",(.60,.42,.17),1,.30,.75,.4,(.85,.68,.38)); real(BRASS,"brushed",(.50,.36,.16),1,.32,.8,.4,(.80,.62,.33))
real(RED,"paint",(.30,.012,.010),.25,.30,.55,.7); real(BLU,"anod",(.020,.075,.24),.9,.33,.5,.7); real(ORC,"plastic",(.70,.17,.018),0,.42,.45,0); real(BLK,"plastic",(.022,.022,.024),0,.50,.45,.15,(.10,.10,.10)); real(TAN,"leather",(.17,.068,.028),0,.44,.35,0)
real(CARB,"carbon",(.024,.025,.027),.2,.30,.25,.12,(.12,.12,.12)); real(RUB,"rubber",(.020,.020,.020),0,.78,.5,0); real(LEA,"leather",(.028,.027,.027),0,.46,.3,0)
for m_,c_ in zip(MATS,((.05,.051,.055),(.45,.455,.46),None,(.02,.02,.021),(.14,.142,.148),(.14,.147,.155),None)):
    if c_ and m_ not in(BRASS,RUB): real(m_,"cast" if c_[0]<.2 else "brushed",c_,.9 if c_[0]>.03 else 0,.36,.65,.6)
for m_ in(GUN,DARK): real(m_,"cast",(.075,.077,.08),.85,.44,.65,.7)
real(PNT,"paint",(.040,.043,.048),.75,.26,.2,.1)
# 주변 풍경: 배경 사진을 이어 붙여 금속에 실제 공항 건물과 하늘이 비치게 한다
ef=os.path.join(HERE,"env7.exr")
if not os.path.exists(ef):
    im_=cv2.imread(os.path.join(HERE,"BG.png")).astype(np.float32)/255; li=np.where(im_<=.04045,im_/12.92,((im_+.055)/1.055)**2.4); eh,ew_=512,1024
    az=np.linspace(math.pi,-math.pi,ew_,endpoint=False); el=np.linspace(math.pi/2,-math.pi/2,eh); AZ,EL=np.meshgrid(az,el); fx=cam[0]*1000; ya,pi_=cam[4],cam[5]; hw=math.atan(W/2/fx)*.96
    d=(AZ-ya+math.pi)%(2*math.pi)-math.pi; d=np.abs((d+hw)%(4*hw)-2*hw)-hw; X_=W/2-fx*np.tan(d); e2=np.clip(EL-pi_,-.55,math.atan(H/2/fx)*.97); Y_=H/2-fx*np.tan(e2)/np.cos(d)
    E_=cv2.remap(li,X_.astype(np.float32),np.clip(Y_,2,H-3).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); lum=E_.mean(2,keepdims=True); E_=E_*(1+1.3*np.clip((lum-.72)/.2,0,1))        # 하늘은 사진에서 하얗게 날아간 만큼 더 밝다
    up_=np.clip((EL-.5)/.5,0,1)[...,None]; E_=E_*(1-up_)+up_*np.array([1.65,1.60,1.55]); g=np.clip((-EL-.35)/.3,0,1)[...,None]; E_=E_*(1-g)+g*np.array([.13,.135,.14]); E_=cv2.GaussianBlur(E_.astype(np.float32),(0,0),1.2)
    I=bpy.data.images.new("env7",ew_,eh,float_buffer=True); I.colorspace_settings.name="Non-Color"; a=np.ones((eh,ew_,4),np.float32); a[...,:3]=E_[::-1,:,::-1]; I.pixels.foreach_set(a.ravel()); I.filepath_raw=ef; I.file_format="OPEN_EXR"; I.save()
EI=bpy.data.images.load(ef); EI.colorspace_settings.name="Non-Color"; wn=S.world.node_tree; et=wn.nodes.new("ShaderNodeTexEnvironment"); et.image=EI; bg_=[n for n in wn.nodes if n.type=="BACKGROUND"][0]; wn.links.new(et.outputs[0],bg_.inputs[0]); bg_.inputs[1].default_value=ENVS; print("ENV strength",bg_.inputs[1].default_value)

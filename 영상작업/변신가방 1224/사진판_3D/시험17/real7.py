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
    def photo(name,size):                             # 실제 사진에서 뽑은 무늬를 부품에 붙인다(세 방향에서 비춰 이어 붙임)
        i=bpy.data.images.get(name) or bpy.data.images.load(os.path.join(HERE,name)); i.colorspace_settings.name="Non-Color"; g=N_(nt,"ShaderNodeMapping"); g.inputs["Scale"].default_value=(1/size,)*3; L(P,g.inputs[0]); n=N_(nt,"ShaderNodeTexImage"); n.image=i; n.projection="BOX"; n.projection_blend=.3; L(g.outputs[0],n.inputs[0]); return n.outputs[0]
    big=noise(6,5,.6); fine=noise(90,3); st=N_(nt,"ShaderNodeMapping"); st.inputs["Scale"].default_value=(5,1300,1300); L(P,st.inputs[0]); br=noise(1,2,.5,st.outputs[0])
    s2=N_(nt,"ShaderNodeMapping"); s2.inputs["Rotation"].default_value=(.5,.9,.7); s2.inputs["Scale"].default_value=(5,260,60); L(P,s2.inputs[0]); PS=photo("ph_scr.png",.22); PF=photo("ph_scf.png",.30); PP=photo("ph_pit.png",.16); PG=photo("ph_grm.png",.34); scr=mp(PS,.72,.92,0,.25 if kind=="turned" else .7)         # 드문드문 난 긁힘
    bv=N_(nt,"ShaderNodeBevel"); bv.samples=4; bv.inputs[0].default_value=bev; ge=N_(nt,"ShaderNodeNewGeometry"); dt=N_(nt,"ShaderNodeVectorMath",operation="DOT_PRODUCT"); L(bv.outputs[0],dt.inputs[0]); L(ge.outputs["Normal"],dt.inputs[1]); ed=mp(dt.outputs["Value"],.995,.90,0,1); ew=mth("MULTIPLY",ed,mp(noise(38,4,.7),.42,.62,0,1)); ew=mth("MULTIPLY",ew,wear)
    ao=N_(nt,"ShaderNodeAmbientOcclusion"); ao.samples=4; ao.inputs["Distance"].default_value=.05; cr=mp(ao.outputs["AO"],.25,.85,1,0); gm=mth("MULTIPLY",cr,mp(big,.30,.62,.35,1)); spot=mp(PG,.42,.12,0,.08 if kind=="turned" else .20 if kind in("brushed","crinkle","anod") else .42); gr=mth("MULTIPLY",mth("MAXIMUM",gm,spot),dirt)
    va=mp(big,.3,.7,.80,1.18); vr=mp(oi.outputs["Random"],0,1,1. if kind=="rubber" else .90,1. if kind=="rubber" else 1.08); cv=N_(nt,"ShaderNodeCombineColor"); q=mth("MULTIPLY",va,vr); [L(q,cv.inputs[i]) for i in range(3)]
    c=mix(1.,col,cv.outputs[0],"MULTIPLY"); ro=mth("ADD",mp(big,.3,.7,-.07,.10),mth("ADD",mp(fine,.3,.7,-.04,.05),rough)); hgt=None; bs,bd=.25,.0006
    if kind=="brushed": ro=mth("ADD",ro,mp(br,.3,.7,-.045,.055)); hgt=br; bs=.13; bd=.0003; b.inputs["Anisotropic"].default_value=.55
    elif kind=="cast": hgt=noise(520,5,.68); bs=.38; bd=.0006; c=mix(mp(noise(48,5,.7),.35,.7,0,.35),c,(col[0]*.45,col[1]*.44,col[2]*.42)); ro=mth("ADD",ro,mp(noise(75,4,.7),.3,.7,-.10,.14))
    elif kind=="turned":                              # 선반으로 깎은 동심원 자국
        sx=N_(nt,"ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sx.inputs[0]); rr_=mth("SQRT",mth("ADD",mth("MULTIPLY",sx.outputs[0],sx.outputs[0]),mth("MULTIPLY",sx.outputs[2],sx.outputs[2])),0); cx=N_(nt,"ShaderNodeCombineXYZ"); L(mth("MULTIPLY",rr_,1100),cx.inputs[0]); hgt=noise(1,2,.6,cx.outputs[0]); bs=.35; bd=.0004; ro=mth("ADD",ro,mp(hgt,.3,.7,-.08,.12)); c=mix(mp(hgt,.35,.7,.30,0),c,(col[0]*.55,col[1]*.54,col[2]*.52)); b.inputs["Anisotropic"].default_value=.7
    elif kind=="crinkle":
        v=N_(nt,"ShaderNodeTexVoronoi"); v.feature="SMOOTH_F1"; v.inputs["Scale"].default_value=620; L(P,v.inputs["Vector"]); hgt=v.outputs[0]; bs=.22; bd=.0005; ro=mth("ADD",ro,mp(hgt,0,.6,-.10,.12))
    elif kind=="braid":
        w1=N_(nt,"ShaderNodeTexWave"); w1.bands_direction="DIAGONAL"; w1.inputs["Scale"].default_value=130; L(P,w1.inputs["Vector"]); m2=N_(nt,"ShaderNodeMapping"); m2.inputs["Scale"].default_value=(-1,1,1); L(P,m2.inputs[0]); w2=N_(nt,"ShaderNodeTexWave"); w2.bands_direction="DIAGONAL"; w2.inputs["Scale"].default_value=130; L(m2.outputs[0],w2.inputs["Vector"]); hgt=mth("MAXIMUM",w1.outputs[1],w2.outputs[1]); bs=.7; bd=.0008; c=mix(mp(hgt,.3,.9,.75,0),c,(.010,.010,.010))
    elif kind in("paint","anod"): hgt=noise(160,2); bs=.05; bd=.0004
    elif kind=="plastic": hgt=noise(420,2); bs=.35; bd=.0004
    elif kind=="rubber": hgt=noise(300,4,.7); bs=.5; bd=.0008; c=mix(mp(noise(9,7,.75,tc.outputs["Object"]),.40,.75,.05,.20),c,(.075,.069,.060))
    elif kind=="leather":
        v=N_(nt,"ShaderNodeTexVoronoi"); v.feature="DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value=210; L(P,v.inputs["Vector"]); hgt=mp(v.outputs[0],0,.25,0,1); bs=.6; bd=.0010; ro=mth("ADD",ro,mp(hgt,0,1,.12,-.05)); c=mix(mp(hgt,0,.6,.45,0),c,(.03,.012,.006))
    elif kind=="carbon":
        # 능직: 45도로 엇갈리는 실 다발
        sx=N_(nt,"ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sx.inputs[0]); f=230.; a=mth("ADD",mth("ADD",sx.outputs[0],mth("MULTIPLY",sx.outputs[2],.73)),0); e=mth("ADD",sx.outputs[1],mth("MULTIPLY",sx.outputs[2],.68)); tw=mth("FRACT",mth("DIVIDE",mth("ADD",mth("FLOOR",mth("MULTIPLY",a,f),0),mth("FLOOR",mth("MULTIPLY",e,f),0)),4),0); w=mth("GREATER_THAN",tw,.49); c=mix(w,(col[0]*.55,col[1]*.55,col[2]*.58),(col[0]*1.7,col[1]*1.7,col[2]*1.75)); ro=mth("ADD",mth("MULTIPLY",w,.16),rough); hgt=w; bs=.10; bd=.0003
    if kind not in("carbon","braid"): ro=mth("ADD",ro,mth("ADD",mp(PF,.15,.85,-.06,.08),mp(PG,.2,.8,.03,-.03)))
    if kind in("cast","rubber","plastic","crinkle"): hgt=mth("ADD",hgt,mth("MULTIPLY",PP,1.3))
    if hgt is not None:
        bu=N_(nt,"ShaderNodeBump"); bu.inputs["Strength"].default_value=bs; bu.inputs["Distance"].default_value=bd; L(hgt,bu.inputs["Height"]); (L(bv.outputs[0],bu.inputs["Normal"]) if kind!="rubber" else 0); L(bu.outputs[0],b.inputs["Normal"])
    me_=met
    if kind in("rubber","plastic","leather"): b.inputs["Specular IOR Level"].default_value=.28
    if kind in("paint","carbon","anod"): b.inputs["Coat Weight"].default_value={"paint":.9,"carbon":.75,"anod":.15}[kind]; b.inputs["Coat Roughness"].default_value=.06
    if kind not in("rubber","leather"):
        c=mix(ew,c,edge); me_=mth("MAXIMUM",met,mth("MULTIPLY",ew,1)); ro=mth("ADD",ro,mth("MULTIPLY",scr,-.10 if met>.5 else .18)); c=mix(mth("MULTIPLY",scr,.35*wear),c,edge)
    c=mix(gr,c,(.020,.016,.012)); ro=mth("ADD",ro,mth("MULTIPLY",gr,.38)); me_=mth("MULTIPLY",me_,mth("SUBTRACT",1,mth("MULTIPLY",gr,.75)))
    ro=mth("MINIMUM",mth("MAXIMUM",ro,.05),1); L(c,b.inputs["Base Color"]); L(ro,b.inputs["Roughness"]); L(me_,b.inputs["Metallic"]); return m
# v9 색: 원색(빨강·주황·파랑·금색)을 빼고 실제 기계에 있는 색만 쓴다. 생알루미늄, 주철, 흑염, 아연 도금, 열 먹은 스테인리스, 편조 호스
real(ALU,"cast",(.40,.395,.385),1,.33,.85,.5,(.60,.59,.57)); real(TITAN,"brushed",(.235,.225,.21),1,.30,.75,.7,(.50,.49,.46)); real(STEEL[1],"cast",(.050,.050,.051),.75,.50,.8,.8,(.36,.35,.33)); real(STEEL[0],"brushed",(.36,.36,.355),1,.27,.75,.4); real(STEEL[2],"cast",(.026,.026,.027),.6,.55,.8,.7,(.30,.29,.28))
real(COPPER,"brushed",(.30,.225,.175),1,.27,.9,.3,(.50,.42,.34)); real(GOLD,"brushed",(.335,.320,.285),1,.30,.85,.5,(.55,.54,.51)); real(BRASS,"brushed",(.28,.25,.195),1,.33,.9,.5,(.50,.46,.38))
real(RED,"crinkle",(.060,.0065,.0055),0,.46,.75,.55,(.42,.41,.39)); real(BLU,"anod",(.022,.024,.028),.85,.34,.6,.6,(.45,.45,.44)); real(ORC,"braid",(.24,.235,.225),.9,.38,.8,0); real(BLK,"plastic",(.017,.017,.018),0,.52,.6,.2,(.08,.08,.08)); real(TAN,"leather",(.052,.024,.013),0,.46,.5,0)
real(CARB,"carbon",(.018,.0185,.020),.2,.28,.35,.12,(.10,.10,.10)); real(RUB,"rubber",(.016,.0155,.015),0,.80,.6,0); real(LEA,"leather",(.022,.021,.021),0,.48,.4,0)
for m_,c_ in zip(MATS,((.040,.041,.043),(.38,.378,.37),None,(.016,.016,.0165),(.105,.105,.107),(.10,.105,.11),None)):
    if c_ and m_ not in(BRASS,RUB): real(m_,"cast" if c_[0]<.2 else "brushed",c_,.9 if c_[0]>.03 else 0,.38,.8,.6)
for m_ in(GUN,DARK): real(m_,"cast",(.055,.056,.058),.85,.46,.8,.7)
real(CNR,"anod",(.085,.086,.090),.95,.30,.45,.45,(.55,.55,.54)); real(PST,"brushed",(.52,.52,.515),1,.13,.45,.1)
real(PNT,"paint",(.030,.032,.036),.75,.24,.2,.1)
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

# 금속은 주변의 밝고 어두운 차이를 더 또렷하게 비춘다(흐린 하늘만 비치면 석고처럼 허옇다)
lp=wn.nodes.new("ShaderNodeLightPath"); gm=wn.nodes.new("ShaderNodeGamma"); gm.inputs[1].default_value=1.75; mxw=wn.nodes.new("ShaderNodeMix"); mxw.data_type="RGBA"; wn.links.new(et.outputs[0],gm.inputs[0]); wn.links.new(lp.outputs["Is Glossy Ray"],mxw.inputs[0]); wn.links.new(et.outputs[0],mxw.inputs[6]); wn.links.new(gm.outputs[0],mxw.inputs[7]); wn.links.new(mxw.outputs[2],bg_.inputs[0])

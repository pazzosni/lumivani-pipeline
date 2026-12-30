"""v10: 실제 카메라로 찍은 것처럼. film8.py 뒤에서 exec 된다(초점, 하늘빛 대비, 고무·플라스틱의 뿌연 반사 제거)"""
FN=float(os.environ.get("FN","2.8")); GAM=float(os.environ.get("GAM","2.3")); DIFS=float(os.environ.get("DIFS",".62"))
# 하늘빛: 흩어지는 빛은 줄여 그늘을 깊게, 비치는 풍경은 밝고 어두움이 또렷하게
gm.inputs[1].default_value=GAM
_mx=wn.nodes.new("ShaderNodeMix"); _mx.data_type="RGBA"; _mx.blend_type="MULTIPLY"; _mx.inputs[0].default_value=1; _l=mxw.inputs[6].links[0].from_socket; wn.links.new(_l,_mx.inputs[6]); _tc=wn.nodes.new("ShaderNodeTexCoord"); _sx=wn.nodes.new("ShaderNodeSeparateXYZ"); wn.links.new(_tc.outputs["Generated"],_sx.inputs[0]); _mr=wn.nodes.new("ShaderNodeMapRange"); [setattr(_mr.inputs[i_],"default_value",v_) for i_,v_ in((1,-.05),(2,.85),(3,.12),(4,1.55))]; wn.links.new(_sx.outputs[2],_mr.inputs[0]); wn.links.new(_mr.outputs[0],_mx.inputs[7]); wn.links.new(_mx.outputs[2],mxw.inputs[6])
for m_ in(RUB,BLK,CARB):
    for n_ in m_.node_tree.nodes:
        if n_.type=="BSDF_PRINCIPLED": n_.inputs["Specular IOR Level"].default_value={RUB:.16,BLK:.30,CARB:.45}[m_]
# 초점: 화면 가운데에 있는 가장 가까운 부품을 따라간다(컷마다 부드럽게)
def focus_raw():
    cm=co.matrix_world.inverted(); K=[]
    asp=S.render.resolution_x/S.render.resolution_y; hv=12/cd.lens
    for o_ in ALL:
        if o_.type!="MESH" or o_.hide_render or o_.name[:2] in("sm","pg","pw") or not o_.data.polygons: continue
        c_=cm@(o_.matrix_world@(sum((V(b_) for b_ in o_.bound_box),V())/8))
        if c_.z>-.25: continue
        x_,y_=c_.x/-c_.z/(hv*asp),c_.y/-c_.z/hv
        if abs(x_)<.62 and abs(y_)<.45: K.append((-c_.z-.35*max(o_.dimensions)*max(abs(s_) for s_ in o_.scale)*.5))
    return float(np.percentile(K,30)) if len(K)>1 else (K[0] if K else np.nan)
def focus_table():
    fj=os.path.join(HERE,"focus10.json"); import json
    if os.path.exists(fj): return json.load(open(fj))
    T_=[]
    for i_ in range(len(CN)):
        r_=[]
        for f_ in range(F0[i_],F0[i_+1]): pose9(f_,i_); bpy.context.view_layer.update(); r_.append(focus_raw())
        r_=np.array(r_); ok_=~np.isnan(r_); r_=np.interp(np.arange(len(r_)),np.where(ok_)[0],r_[ok_]) if ok_.any() else np.full(len(r_),3.)
        w_=np.exp(-.5*(np.arange(-18,19)/7.)**2); w_/=w_.sum(); T_+=np.convolve(np.pad(r_,18,"edge"),w_,"valid").tolist()
    json.dump(T_,open(fj,"w")); return T_
FT=focus_table(); cd.dof.use_dof=True; cd.dof.aperture_fstop=FN; cd.dof.aperture_blades=7
_pose9=pose9
def pose9(f,cut):
    _pose9(f,cut); cd.dof.use_dof=True; cd.dof.focus_distance=max(.3,FT[min(len(FT)-1,max(0,int(f)))])

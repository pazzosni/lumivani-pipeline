# -*- coding: utf-8 -*-
"""python r12.py pass|key|smoke|base 폴더 폭 장목록 k n [gpu]
pass=부품 번호·부품 안 좌표·깊이·움직임, key=흐림 없는 또렷한 장(사진으로 바꿀 원본), smoke=연기만, base=바퀴 고리를 뺀 v10 렌더"""
import sys,os,numpy as np
A_=list(sys.argv); H_=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(H_,'film10.py'),encoding='utf-8').read(); src=src[:src.rindex('if __name__=="__main__":')]
__file__=os.path.join(H_,'film8.py'); sys.argv=['film8.py','x']; exec(compile(src,'film10.py','exec'))
exec(compile(open(os.path.join(H_,'terms13.py'),encoding='utf-8').read(),'terms13.py','exec'))
if on("V"): ST.visible_glossy=False      # 젖은 길에 김 덩어리의 둥근 경계가 비치지 않게
# 바퀴 림의 청록 발광 면을 검은 금속으로(길에 비치던 청록 줄 없앰), 물방울은 투명하고 둥근 물로
for o in bpy.data.objects:
    if o.type=="MESH" and o.name.split(".")[0]=="rim":
        q=[m.name.split(".")[0] if m else "" for m in o.data.materials]
        if "cy" in q:
            for p in o.data.polygons:
                if p.material_index==q.index("cy"): p.material_index=q.index("blk7")
if on("P"):
    import bmesh
    b_=bmesh.new(); bmesh.ops.create_icosphere(b_,subdivisions=2,radius=.8); [setattr(x,"smooth",True) for x in b_.faces]; b_.to_mesh(dme); b_.free(); dme.update()
    q=[n for n in DROPM.node_tree.nodes if n.type=="BSDF_PRINCIPLED"][0]
    for k,v in(("Base Color",(1,1,1,1)),("Metallic",0),("Roughness",.02),("Transmission Weight",1),("IOR",1.33)):
        [DROPM.node_tree.links.remove(l) for l in list(q.inputs[k].links)]; q.inputs[k].default_value=v
md_,out_,w_=A_[1],os.path.join(H_,A_[2]),int(A_[3]); FR_=eval(A_[4])[int(A_[5])::int(A_[6])]; os.makedirs(out_,exist_ok=True); gpu_="gpu" in A_
WG_={w[0].name for w in WG}|{o.name for o in bpy.data.objects if o.name.split(".")[0]=="wg"}; OBS=[o for o in bpy.data.objects if o.type=="MESH"]
if md_=="pass": OBS=[o for o in OBS if o.name.split(".")[0] not in("ibx","tys","zzr0","zzr1","zzr2","zzr3","zzr4","zzp")]      # 시험16에서 더한 숨은 부품 5개는 번호를 매기지 않는다(pass_index 0): 옛 번호판과 번호가 같게
FX_=("pf","spk","chip","vol"); PL_=("pg","pw","ground","man"); nm_=lambda o:o.name.split(".")[0]
def off_():
    for o in OBS:
        if o.name in WG_: o.hide_render=True
setup(w_,round(w_*16/9),dict(key=96,smoke=32,base=64).get(md_,1),gpu_); S.render.film_transparent=md_=="smoke"; S.cycles.max_bounces=4; S.cycles.transparent_max_bounces=64; S.render.use_persistent_data=True
if md_=="base":
    _p9b=pose9
    def pose9(f,cut): _p9b(f,cut); off_()
if md_=="pass":
    S.cycles.max_bounces=0; S.cycles.use_denoising=False; S.cycles.pixel_filter_type="BOX"; S.cycles.filter_width=.01; S.render.use_motion_blur=False; S.cycles.use_adaptive_sampling=False
    VL=S.view_layers[0]; VL.use_pass_z=True; VL.use_pass_combined=False
    for n_,t_ in(("loc","COLOR"),("oid","VALUE"),("emi","VALUE")): a_=VL.aovs.add(); a_.name=n_; a_.type=t_
    for i_,o in enumerate(OBS): o.pass_index=i_+1
    for o in SLT: o.pass_index=OBS.index(CLR[0])+1
    FPL.pass_index=0
    for m in bpy.data.materials:
        nt=m.node_tree
        if nt is None: continue
        b=[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"]; em=m.name.split(".")[0] in("cy","og","rd","wv","led") or any(n.inputs["Emission Strength"].default_value>0 for n in b)
        N=nt.nodes.new; tc=N("ShaderNodeTexCoord"); oi=N("ShaderNodeObjectInfo"); a=N("ShaderNodeOutputAOV"); c=N("ShaderNodeOutputAOV"); e=N("ShaderNodeOutputAOV"); a.aov_name="loc"; c.aov_name="oid"; e.aov_name="emi"; e.inputs["Value"].default_value=float(em); nt.links.new(tc.outputs["Object"],a.inputs["Color"]); nt.links.new(oi.outputs["Object Index"],c.inputs["Value"])
    # 투명한 면은 번호·좌표를 쓰지 않게, 불투명도(반올림)를 곱하고 면도 완전 투명/불투명으로 (겹친 면의 번호가 더해지던 것 고침)
    def op_(nt,n):
        def V(x):
            v=nt.nodes.new("ShaderNodeValue"); v.outputs[0].default_value=x; return v.outputs[0]
        def M(o,a,b=None):
            m=nt.nodes.new("ShaderNodeMath"); m.operation=o; nt.links.new(a,m.inputs[0]); (b is not None) and nt.links.new(b,m.inputs[1]); return m.outputs[0]
        if n.type=="BSDF_TRANSPARENT": return V(0.)
        if n.type!="MIX_SHADER": return V(1.)
        i=n.inputs; g=lambda k: op_(nt,i[k].links[0].from_node) if i[k].links else V(0.); f=i[0].links[0].from_socket if i[0].links else V(i[0].default_value)
        return M("ADD",M("MULTIPLY",g(1),M("SUBTRACT",V(1.),f)),M("MULTIPLY",g(2),f))
    for m in bpy.data.materials:
        nt=m.node_tree
        if nt is None or not any(n.type=="BSDF_TRANSPARENT" for n in nt.nodes): continue
        O=[n for n in nt.nodes if n.type=="OUTPUT_MATERIAL" and n.is_active_output][0]
        if not O.inputs[0].links: continue
        r=nt.nodes.new("ShaderNodeMath"); r.operation="GREATER_THAN"; r.inputs[1].default_value=.5; nt.links.new(op_(nt,O.inputs[0].links[0].from_node),r.inputs[0]); r=r.outputs[0]
        for n in [n for n in nt.nodes if n.type=="OUTPUT_AOV"]:
            if n.aov_name=="loc":
                w=nt.nodes.new("ShaderNodeVectorMath"); w.operation="SCALE"; nt.links.new(n.inputs["Color"].links[0].from_socket,w.inputs[0]); nt.links.new(r,w.inputs["Scale"]); nt.links.new(w.outputs[0],n.inputs["Color"])
            else:
                w=nt.nodes.new("ShaderNodeMath"); w.operation="MULTIPLY"; q=n.inputs["Value"]
                if q.links: nt.links.new(q.links[0].from_socket,w.inputs[0])
                else: w.inputs[0].default_value=q.default_value
                nt.links.new(r,w.inputs[1]); nt.links.new(w.outputs[0],q)
        X=nt.nodes.new("ShaderNodeMixShader"); T=nt.nodes.new("ShaderNodeBsdfTransparent"); E=nt.nodes.new("ShaderNodeEmission"); nt.links.new(r,X.inputs[0]); nt.links.new(T.outputs[0],X.inputs[1]); nt.links.new(E.outputs[0],X.inputs[2]); nt.links.new(X.outputs[0],O.inputs[0])
    S.render.image_settings.media_type="MULTI_LAYER_IMAGE"; S.render.image_settings.file_format="OPEN_EXR_MULTILAYER"; S.render.image_settings.color_depth="32"; S.render.image_settings.exr_codec="ZIP"
    open(os.path.join(out_,"names.txt"),"w").write("\n".join(o.name for o in OBS))
    vp_=lambda: np.array(co.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=S.render.resolution_x,y=S.render.resolution_y))@np.linalg.inv(np.array(co.matrix_world))
    MW_=lambda: np.array([np.array(o.matrix_world) for o in OBS],'f4')
for f_ in FR_:
    i_=max(j for j in range(len(CN)) if f_>=F0[j]); p_=os.path.join(out_,f"{f_:04d}."+("exr" if md_=="pass" else "png"))
    if os.path.exists(p_): continue
    if md_=="base": shot8(f_,p_); print(md_,f_,flush=True); continue
    for o in ALL+[co]: o.animation_data_clear()
    if md_=="pass":
        d_={}
        for t_,q_ in(("a",0 if f_==F0[i_] else -.25),("b",0 if f_==F0[i_+1]-1 else .25),("",0)): pose9(f_+q_,i_); bpy.context.view_layer.update(); d_["M"+t_]=MW_(); d_["VP"+t_]=vp_()
        hd_=np.array([o.hide_render for o in OBS])
    pose9(f_,i_); off_(); S.render.use_motion_blur=False
    sm_=[o for o in OBS if nm_(o) in FX_ and not o.hide_render]
    if md_=="smoke":
        if not sm_: continue
        for o in OBS: o.is_holdout=nm_(o) not in FX_; 
        for o in OBS:
            if nm_(o) in PL_: o.hide_render=True
    else:
        cd.dof.use_dof=False
        if md_=="key": NL.energy=0; FL_.energy=0
        [setattr(o,"hide_render",True) for o in sm_]
    if md_=="pass":
        for o in OBS:
            if nm_(o) in PL_: o.hide_render=True
        d_["hid"]=np.array([o.hide_render for o in OBS]); np.savez_compressed(p_[:-4]+".npz",foc=cd.dof.focus_distance,lens=cd.lens,fn=cd.dof.aperture_fstop,**d_)
    bpy.context.view_layer.update(); S.render.filepath=p_; bpy.ops.render.render(write_still=True); print(md_,f_,flush=True)

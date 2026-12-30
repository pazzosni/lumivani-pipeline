import sys,os
s=open('r12.py',encoding='utf-8').read(); s=s[:s.index('for f_ in FR_:')]
s+='''
os.makedirs(os.path.join(H_,"옛시험/경계"),exist_ok=True); S.cycles.samples=24
i_=max(j for j in range(len(CN)) if 62>=F0[j])
dg=None
def go(n):
    S.render.use_motion_blur=False; S.render.filepath=os.path.join(H_,"옛시험","경계",n+".png"); bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
pose9(62,i_); go("a_그대로")
ST.hide_render=True; go("b_김없음"); ST.hide_render=False
e=NL.energy; NL.energy=0; go("c_점조명없음"); NL.energy=e
sl.energy=0; go("d_해없음")
import mathutils
for yy in(.70,.80,.90):
    fr=[co.matrix_world@v for v in cd.view_frame(scene=S)]; tl,bl,br=[ [q for q in fr][k] for k in(3,2,1)]
    pt=tl+(bl-tl)*yy+(br-bl)*.3; o0=co.matrix_world.translation; r=S.ray_cast(bpy.context.evaluated_depsgraph_get(),o0,(pt-o0).normalized()); print("ZZ",yy,r[0],r[4].name if r[4] else None,tuple(round(x,2) for x in r[1]))
print("ZZ lights",[(o.name,o.data.type,round(o.data.energy,1),o.hide_render) for o in bpy.data.objects if o.type=="LIGHT" and o.data.energy>0 and not o.hide_render][:20])
'''
sys.argv=['r12.py','base','hd11','480','[300]','0','1','gpu']; __file__=os.path.abspath('r12.py'); exec(compile(s,'r12.py','exec'))

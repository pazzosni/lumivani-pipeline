import os
H0=os.path.dirname(os.path.abspath(__file__)); s=open(os.path.join(H0,'r12.py'),encoding='utf-8').read(); s=s[:s.index('for f_ in FR_:')]
exec(compile(s,'r12.py','exec'))
for f in range(486,605):
    i=max(j for j in range(len(CN)) if f>=F0[j]); pose9(f,i); bpy.context.view_layer.update(); o=[]
    for b,_,l,p in BM:
        if b.hide_render: o.append('꺼짐'); continue
        q=b.matrix_world.inverted()@co.matrix_world.translation; r=math.hypot(q.x,q.y); z=-q.z; o.append(f'z{z:.2f} r{r:.2f} 반지름{.05+.13*z:.2f}'+(' 안' if 0<z<3.8 and r<.05+.13*z else ''))
    print('빛',f,*o)

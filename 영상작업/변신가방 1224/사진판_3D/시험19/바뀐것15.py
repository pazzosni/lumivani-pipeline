import os
H0=os.path.dirname(os.path.abspath(__file__)); s=open(os.path.join(H0,'r12.py'),encoding='utf-8').read(); s=s[:s.index('for f_ in FR_:')]
exec(compile(s,'r12.py','exec'))
P={}
for f in (490,491,492,493):
    i=max(j for j in range(len(CN)) if f>=F0[j]); pose9(f,i); bpy.context.view_layer.update()
    Q={o.name:(o.hide_render,tuple(round(x,3) for r in o.matrix_world for x in r),o.type) for o in bpy.data.objects}
    for n in Q:
        if P and n in P:
            a,b=P[n],Q[n]
            if a[0]!=b[0]: print('바뀜 숨김',f,n,b[2],a[0],'->',b[0],[b[1][3],b[1][7],b[1][11]])
            elif not b[0]:
                d=max(abs(x-y) for x,y in zip(a[1],b[1]))
                if d>.15: print('바뀜 이동',f,n,b[2],round(d,2),[a[1][3],a[1][7],a[1][11]],[b[1][3],b[1][7],b[1][11]])
    P=Q

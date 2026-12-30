import sys,os
s=open('r12.py',encoding='utf-8').read(); s=s[:s.index('for f_ in FR_:')]
s+='''
for o in bpy.data.objects:
    n=o.name.split(".")[0]
    if n in("rim","chip") : print("ZZ",o.name,[m.name for m in o.data.materials],len(o.data.polygons)); 
    if n=="chip": break
import collections
for o in bpy.data.objects:
    if o.name.split(".")[0] in("rim","tyr","spo","nut"):
        c=collections.Counter(p.material_index for p in o.data.polygons); print("ZZ",o.name,[(m.name,c[i],[ (n.type,[round(x,2) for x in n.inputs[0].default_value] if n.type=="EMISSION" else "") for n in m.node_tree.nodes if "EMISSION" in n.type or (n.type=="BSDF_PRINCIPLED" and n.inputs["Emission Strength"].default_value>0)]) for i,m in enumerate(o.data.materials)])
print("ZZ cy users",sorted({o.name.split(".")[0] for o in bpy.data.objects if o.type=="MESH" for m in o.data.materials if m and m.name.split(".")[0] in("cy","wv","led","og","rd")}))
'''
sys.argv=['r12.py','base','hd11','1080','[300]','0','1']; __file__=os.path.abspath('r12.py'); exec(compile(s,'r12.py','exec'))

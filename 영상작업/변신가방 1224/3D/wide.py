import shot; from shot import *
import json
# 샷: 이름 (확대, 중심x, 중심y, 시작초, 끝초, 조리개)
SH={"a":(3.3,436,700,.0,1.1),"b":(1.45,432,665,1.05,3.15),"c":(1.22,424,635,2.95,6.75)}
n=sys.argv[1]; z,zx,zy,t0,t1=SH[n]; shot.ZOOM,shot.ZX,shot.ZY=z,zx,zy
w,h=int(sys.argv[3]),int(sys.argv[4]); CF=shot.setup_wide(w,h,int(sys.argv[5])); ap=place(CF); world_photo()
os.makedirs(sys.argv[2],exist_ok=True)
if len(sys.argv)>6:
    for k,t in enumerate(map(float,sys.argv[6].split(","))): ap(t); S.render.use_motion_blur=False; S.render.filepath="%s/%s_%02d.png"%(sys.argv[2],n,k); bpy.ops.render.render(write_still=True)

else:
    bake_objs=[o for o,_ in ANIM]+TO+[l[0] for l in LS]; nf=int(round((t1-t0)*30)); prev={}
    S.frame_start=0; S.frame_end=nf-1
    for k in range(-1,nf+1):
        ap(t0+k/30)
        for o in bake_objs:
            o.rotation_mode="QUATERNION"; q=o.rotation_quaternion.copy()
            if o.name in prev and prev[o.name].dot(q)<0: q=-q; o.rotation_quaternion=q
            prev[o.name]=q
            for c in ("location","rotation_quaternion","scale"): o.keyframe_insert(c,frame=k)
    S.render.filepath="%s/%s_####.png"%(sys.argv[2],n); S.render.use_overwrite=False; bpy.ops.render.render(animation=True)

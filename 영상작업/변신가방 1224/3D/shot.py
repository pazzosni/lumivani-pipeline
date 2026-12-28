import sys; sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from scene import *
# 사진 좌표: X 오른쪽, 안쪽(먼 쪽)=+Yc. 차는 카메라를 향하고 살짝 비켜 선다
F=1000.; HZ=605.; CH=.85; DIST=7.0; LAT=.50; YAW=math.radians(float(os.environ.get("YAW","-14")))
def carframe(): return M.Translation((LAT,DIST,0))@R(-math.pi/2+YAW,"Z")
ZOOM=1.;ZX=360.;ZY=640.
def setup_wide(w=720,h=1280,sp=48):
    CF=carframe(); inv=CF.inverted()
    root=bpy.data.objects.new("envroot",None); S.collection.objects.link(root)
    c=cam((0,0,CH),(0,5,CH),24); c.data.sensor_height=36; c.data.lens=36*F*ZOOM/1280; c.data.shift_x=(ZX-360)*ZOOM/1280; c.data.shift_y=(HZ-ZY)*ZOOM/1280
    # 바닥: 그림자와 반사만 받는 면
    g=box("envg",(60,60,.02),mat("g",(.36,.355,.35),0,.42),0,(0,20,-.01)); g.is_shadow_catcher=True
    S.render.film_transparent=True; cyc(w,h,sp,not os.environ.get("NOMB")); return CF
def place(CF):   # 모든 부품을 차 좌표 -> 장면 좌표로
    e=bpy.data.objects.new("carroot",None); S.collection.objects.link(e); e.matrix_world=CF
    for o in [o for o,_ in ANIM]+TO+[l[0] for l in LS]: o.parent=e
    global apply
    import builtins
    def ap(t):
        for o,f in ANIM: o.matrix_basis=f(t)
        Wm=rig.pose(ts,TE,[pack(g,t) for g in range(4)],t)
        for o,w in zip(TO,Wm): o.matrix_basis=w
        for o,l,own in LS: o.matrix_basis=Wm[own]@l
    return ap

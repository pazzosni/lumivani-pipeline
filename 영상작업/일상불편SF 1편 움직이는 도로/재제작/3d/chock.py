"""1편 3번 컷: 도로 홈에서 강철 받침 두 개가 올라와 타이어를 문다. 단위 m, 30fps.
실행: python chock.py 출력폴더 --frames 0,40,80 --w 540 --samples 48 [--gpu]"""
import bpy, bmesh, math, sys, argparse, random
from mathutils import Vector, noise
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--frames", default="0,45,85")
ap.add_argument("--w", type=int, default=540); ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--gpu", action="store_true"); ap.add_argument("--blend")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; random.seed(3)
N = 84; S.frame_start, S.frame_end = 0, N; S.render.fps = 30

# ---------- 재질 ----------
def mat(name, col, rough, metal=0, bump=0, scale=40, wear=None, wear_scale=9, rough_var=.15):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = wear_scale
    n.inputs["Detail"].default_value = 10; n.inputs["Roughness"].default_value = .7; nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .42; r.color_ramp.elements[1].position = .62
    w = wear or tuple(c * .55 for c in col); r.color_ramp.elements[0].color = (*w, 1); r.color_ramp.elements[1].color = (*col, 1)
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = max(.03, rough - rough_var); mr.inputs["To Max"].default_value = min(1, rough + rough_var)
    nt.links.new(n.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    if bump:
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = scale; n2.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object"], n2.inputs["Vector"]); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = .004; nt.links.new(n2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m
def asphalt():
    m = mat("asphalt", (.115, .112, .108), .85, 0, .0, wear=(.06, .06, .06), wear_scale=2.2, rough_var=.1); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 95; v.inputs["Randomness"].default_value = 1
    nt.links.new(tc.outputs["Object"], v.inputs["Vector"]); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .9; bp.inputs["Distance"].default_value = .006; bp.invert = True
    nt.links.new(v.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    # 돌 알갱이 색
    hs = nt.nodes.new("ShaderNodeMixRGB"); hs.blend_type = "OVERLAY"; hs.inputs[0].default_value = .55
    src = b.inputs["Base Color"].links[0].from_socket; g = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(v.outputs["Color"], g.inputs[0])
    nt.links.new(src, hs.inputs[1]); nt.links.new(g.outputs[0], hs.inputs[2]); nt.links.new(hs.outputs[0], b.inputs["Base Color"]); return m
RUB = mat("rubber", (.028, .028, .029), .72, 0, .35, 160, wear=(.045, .043, .040), wear_scale=7)
STEEL = mat("steel", (.36, .35, .33), .42, 1, .25, 70, wear=(.17, .13, .10), wear_scale=14)
DARK = mat("dark", (.05, .05, .05), .6, .6, .2); ALLOY = mat("alloy", (.46, .46, .47), .3, 1, .05, 90, wear=(.24, .23, .21), wear_scale=5)
YEL = mat("yellow", (.55, .36, .03), .6, 0, .3, 60, wear=(.16, .14, .11), wear_scale=22); ASP = asphalt()
PAINT = mat("paint", (.33, .34, .345), .28, .1, 0, wear=(.31, .32, .325), wear_scale=3, rough_var=.08)
PAINT.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .8
def obj(name, bm, m, smooth=30):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
        o.modifiers.new("w", "WEIGHTED_NORMAL") if False else None
    return o
def box(name, size, loc, m, bev=.004, parent=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts); o = obj(name, bm, m, 0); o.location = loc
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3
    if parent: o.parent = parent
    return o
def bolt(p, parent=None, r=.011):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r * .95, depth=.009); o = obj("bolt", bm, STEEL, 0); o.location = p
    o.modifiers.new("b", "BEVEL").width = .0012
    if parent: o.parent = parent
R, W = .325, .215   # 타이어 반지름, 폭.  차는 x 방향, 카메라는 -y 쪽
# ---------- 타이어 (단면을 돌려서 만들고 홈을 판다) ----------
prof = [(.205, .085), (.215, .098), (.235, .106), (.262, .110), (.288, .108), (.306, .101), (.317, .088), (.3225, .066), (.3245, .03), (.325, 0)]
prof = prof + [(r, -y) for r, y in prof[-2::-1]]
seg = 288; bm = bmesh.new(); rings = []
for i in range(seg):
    a = 2 * math.pi * i / seg; ring = []
    for k, (r, y) in enumerate(prof):
        ay = abs(y)
        if r > .316 and (i // 4) % 2 == 0 and ay > .05: r -= .0065     # 어깨 홈
        ring.append(bm.verts.new((r * math.sin(a), y, r * math.cos(a))))
    rings.append(ring)
for i in range(seg):
    for k in range(len(prof) - 1): bm.faces.new((rings[i][k], rings[(i + 1) % seg][k], rings[(i + 1) % seg][k + 1], rings[i][k + 1]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); tire = obj("tire", bm, RUB); tire.location = (0, 0, R - .012)
# 바닥에 눌린 모양 + 받침이 물 때 앞뒤가 눌리는 모양(셰이프 키)
def squash(co, bite):
    x, y, z = co; gz = -(R - .012); low = max(0, (-z - .12) / .2)
    y *= 1 + .07 * low * low
    if z < gz: z = gz
    if bite:
        for s in (-1, 1):
            c = Vector((s * .243, 0, -.185)); d = (Vector((x, 0, z)) - c).length; f = math.exp(-(d / .06) ** 2)
            x -= s * .016 * f; z += .009 * f; y *= 1 + .045 * f
    return (x, y, z)
base = [v.co.copy() for v in tire.data.vertices]; tire.shape_key_add(name="Basis")
for v, c in zip(tire.data.shape_keys.key_blocks["Basis"].data, base): v.co = squash(c, 0)
kb = tire.shape_key_add(name="bite")
for v, c in zip(kb.data, base): v.co = squash(c, 1)
# ---------- 휠 ----------
hub = bpy.data.objects.new("hub", None); S.collection.objects.link(hub); hub.location = tire.location; hub.rotation_euler[1] = .35
bm = bmesh.new(); pr = [(.208, -.088), (.200, -.098), (.192, -.090), (.186, -.03), (.180, .05)]; rr = []
for i in range(128):
    a = 2 * math.pi * i / 128; rr.append([bm.verts.new((r * math.sin(a), y, r * math.cos(a))) for r, y in pr])
for i in range(128):
    for k in range(4): bm.faces.new((rr[i][k], rr[(i + 1) % 128][k], rr[(i + 1) % 128][k + 1], rr[i][k + 1]))
rim = obj("rim", bm, ALLOY); rim.parent = hub
for i in range(7):
    a = 2 * math.pi * i / 7
    sp = box("spoke", (.034, .022, .165), (math.sin(a) * .112, -.066, math.cos(a) * .112), ALLOY, .008, hub); sp.rotation_euler[1] = a
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=.05, radius2=.043, depth=.03); c = obj("cap", bm, ALLOY, 0); c.rotation_euler[0] = math.pi / 2; c.location = (0, -.075, 0); c.parent = hub; c.modifiers.new("b", "BEVEL").width = .004
for i in range(5):
    a = 2 * math.pi * i / 5; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=.009, radius2=.009, depth=.02); o = obj("nut", bm, DARK, 0); o.rotation_euler[0] = math.pi / 2; o.location = (math.sin(a) * .034, -.092, math.cos(a) * .034); o.parent = hub
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=.15, radius2=.15, depth=.02); o = obj("disc", bm, STEEL, 0); o.rotation_euler[0] = math.pi / 2; o.location = (0, -.01, 0); o.parent = hub
# ---------- 차체 아래쪽 (휠 아치와 문턱) ----------
bm = bmesh.new(); na, nr = 160, 46; a0 = math.asin((.315 - .17) / .378); g = {}   # 아치 원에서 바깥 네모까지 부챗살로 이은 면
for i in range(na + 1):
    a = -a0 + (math.pi + 2 * a0) * i / na; ca, sa = math.cos(a), math.sin(a); p0 = (.378 * ca, .315 + .378 * sa)
    t = min((1.5 / abs(ca)) if abs(ca) > 1e-6 else 99, ((1.15 - .315) / sa) if sa > 1e-6 else 99); far = (t * ca, max(.17, .315 + t * sa))
    for j in range(nr + 1):
        k = (j / nr) ** 1.8; x = p0[0] + (far[0] - p0[0]) * k; z = p0[1] + (far[1] - p0[1]) * k; d = math.hypot(x, z - .315)
        y = -.125 - .038 * math.sin(max(0, min(1, (z - .17) / .8)) * math.pi) - .022 * math.exp(-((d - .40) / .045) ** 2) + .010 * math.exp(-((z - .80) / .012) ** 2)
        g[i, j] = bm.verts.new((x, y, z))
for i in range(na):
    for j in range(nr): bm.faces.new((g[i, j], g[i, j + 1], g[i + 1, j + 1], g[i + 1, j]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
body = obj("body", bm, PAINT); so = body.modifiers.new("s", "SOLIDIFY"); so.thickness = .02; so.offset = -1
box("sill", (2.2, .05, .07), (1.58, -.10, .165), DARK, .01); box("under", (3.2, 1.4, .05), (0, .95, .26), DARK, 0); box("well", (.95, .02, .9), (0, .16, .6), DARK, 0)
for ob in ("body",): pass
carobj = [o for o in S.collection.objects if o.name.split(".")[0] in ("body", "sill", "under", "well")]
# ---------- 도로 판과 홈 ----------
GX = .47   # 홈 중심
road = box("road", (6, 5, .22), (0, .9, -.11), ASP, 0)
for s in (-1, 1):
    cut = box("cut", (.36, .30, .4), (s * GX, 0, -.05), DARK, 0); cut.hide_render = True; m = road.modifiers.new("c", "BOOLEAN"); m.object = cut; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    box("pit", (.40, .34, .02), (s * GX, 0, -.2), DARK, 0)
    for dy in (-.165, .165): box("fr", (.42, .03, .03), (s * GX, dy, -.0095), STEEL, .003)
    for dx in (-.195, .195): box("fr", (.03, .30, .03), (s * GX + dx, 0, -.0095), STEEL, .003)
    for dx in (-.19, 0, .19):
        for dy in (-.165, .165): bolt((s * GX + dx, dy, .0085))
# 판 이음새 (강철 띠) - 이 길이 판으로 되어 있음을 보여 줌
box("seam", (.016, 5, .10), (.98, .9, -.052), DARK, 0)
for dx in (-.03, .03): box("se", (.04, 5, .02), (.98 + dx, .9, -.0075), STEEL, .002)
# ---------- 받침: 홈 뚜껑이 곧 받침. 곧게 올라온 뒤 타이어 쪽으로 밀고 들어가 문다 ----------
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
for s in (-1, 1):
    root = bpy.data.objects.new("chock", None); S.collection.objects.link(root)
    bm = bmesh.new(); pts = []   # 타이어 곡면에 맞는 오목한 면
    for k in range(17):
        z = -.02 + .150 * k / 16; zz = (R - .012) - z; x = math.sqrt(max(0, (R + .004) ** 2 - zz * zz)); pts.append((x, z))
    x1 = pts[-1][0]; pts += [(x1 + .045, .13), (x1 + .14, .035), (x1 + .14, -.02)]
    for y in (-.125, .125): pass
    f = [[bm.verts.new((s * x, y, z)) for x, z in pts] for y in (-.125, .125)]
    n = len(pts); bm.faces.new(f[0]); bm.faces.new(f[1][::-1])
    for k in range(n): bm.faces.new((f[0][k], f[0][(k + 1) % n], f[1][(k + 1) % n], f[1][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ch = obj("wedge", bm, STEEL, 0); ch.parent = root; b = ch.modifiers.new("b", "BEVEL"); b.width = .005; b.segments = 3; b.limit_method = "ANGLE"
    for dy in (-.09, .09):   # 유압 기둥
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=.02, radius2=.02, depth=.26); o = obj("ram", bm, ALLOY); o.parent = root; o.location = (s * (x1 + .06), dy, -.14)
    for q in range(3):       # 닳은 경고 줄
        st = box("stripe", (.052, .002, .02), (s * (x1 + .035 + q * .036), -.1262, .035 + .0), YEL, 0, root); st.rotation_euler[1] = s * .9
    for dx, z in ((.03, .012), (.115, .012)): 
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=.010, radius2=.0095, depth=.008); o = obj("b", bm, DARK, 0); o.rotation_euler[0] = math.pi / 2; o.location = (s * (x1 + dx), -.129, z); o.parent = root
    delay = 0 if s < 0 else 4
    for fr in range(0, N + 1):
        up = ease((fr - 12 - delay) / 20); inn = ease((fr - 36 - delay) / 13)
        jolt = .004 * math.exp(-max(0, fr - 32 - delay) / 3) * math.sin(max(0, fr - 32 - delay) * 1.5) if fr > 32 + delay else 0
        root.location = (s * (.072 * (1 - inn)), 0, -.155 * (1 - up) + jolt); root.keyframe_insert("location", frame=fr)
for fr in range(0, N + 1):   # 닿은 뒤에만 눌리고, 차가 살짝 들썩인다
    t = ease((fr - 45) / 9); w = max(0, fr - 49); dz = .007 * math.exp(-w / 7) * math.sin(w * .75) if w else 0
    kb.value = t; kb.keyframe_insert("value", frame=fr)
    for o in carobj:
        if fr == 0: o["z0"] = o.location.z
        o.location.z = o["z0"] + dz; o.keyframe_insert("location", index=2, frame=fr)
# ---------- 자잘한 것: 모래, 돌 ----------
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
for v in bm.verts: v.co *= 1 + .35 * noise.noise(v.co * 1.7)
peb = bpy.data.meshes.new("peb"); bm.to_mesh(peb); bm.free(); peb.materials.append(mat("stone", (.16, .15, .14), .9))
for i in range(420):
    x, y = random.uniform(-1.4, 1.4), random.uniform(-1.3, .6)
    if any(abs(x - s * GX) < .22 and abs(y) < .19 for s in (-1, 1)) or (abs(x) < .1 and abs(y) < .13): continue
    o = bpy.data.objects.new("p", peb); S.collection.objects.link(o); r = random.uniform(.0012, .0045) * (1.7 if random.random() < .06 else 1); o.scale = (r, r * random.uniform(.7, 1.2), r * .7); o.location = (x, y, r * .4); o.rotation_euler = [random.uniform(0, 6) for _ in range(3)]
# ---------- 배경: 인도와 가게 벽, 흐린 하늘 ----------
CON = mat("concrete", (.30, .29, .27), .9, 0, .5, 60, wear=(.19, .185, .175), wear_scale=4)
box("curb", (12, .18, .30), (0, 3.6, .0), CON, .015); box("walk", (12, 3, .28), (0, 5.2, .0), CON, 0)
for i, (w, c) in enumerate([(3.0, (.21, .10, .07)), (2.6, (.33, .30, .25)), (3.4, (.12, .14, .15)), (3, (.28, .2, .13))]):
    x = -5.2 + i * 3.3; box("bld", (w, 1, 7), (x, 7.6, 3.5), mat("w%d" % i, c, .85, 0, .4, 30), .02)
    box("win", (w * .7, .1, 1.7), (x, 7.08, 1.45), mat("gl%d" % i, (.03, .035, .04), .08, .2), .02)
box("other", (4.2, 1.6, .62), (-.6, 2.5, .72), mat("carB", (.05, .06, .085), .25, .2), .12)
for x in (-1.9, .8):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=.32, radius2=.32, depth=.2); o = obj("w2", bm, RUB, 0); o.rotation_euler[0] = math.pi / 2; o.location = (x, 1.78, .32)
wd = bpy.data.worlds.new("w"); S.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs["Z"], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.10, .095, .09, 1); e[1].position = 1; e[1].color = (.80, .86, .95, 1); q = e.new(.12); q.color = (.62, .60, .58, 1); bg.inputs[1].default_value = .85
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); S.collection.objects.link(sun); sun.data.energy = 1.7; sun.data.angle = .22; sun.data.color = (1, .90, .78); sun.rotation_euler = (math.radians(52), 0, math.radians(-38))
# ---------- 손에 든 카메라 ----------
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 40; cam.data.sensor_width = 24; cam.data.sensor_fit = "HORIZONTAL"
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 1.56; cam.data.dof.aperture_fstop = 3.2
for fr in range(0, N + 1):
    t = fr / 30; h = lambda k: noise.noise(Vector((t * .9 + k * 7, k, 0))) * .010 + noise.noise(Vector((t * 3.1 + k * 7, k, 5))) * .0022
    kick = .003 * math.exp(-max(0, fr - 49) / 4) * math.sin(max(0, fr - 49) * 1.6) if fr > 49 else 0
    p = Vector((.50 + h(1) - .05 * t / 2.8, -1.55 + h(2), .52 + h(3) + kick)); tgt = Vector((.05 + h(4), -.05, .30 + h(5))); cam.location = p
    cam.rotation_euler = (tgt - p).to_track_quat("-Z", "Y").to_euler(); cam.keyframe_insert("location", frame=fr); cam.keyframe_insert("rotation_euler", frame=fr)
r = S.render; r.engine = "CYCLES"; r.resolution_x = A.w; r.resolution_y = A.w * 16 // 9; r.use_motion_blur = True; r.motion_blur_shutter = .5; c = S.cycles; c.samples = A.samples; c.use_denoising = True; c.max_bounces = 4; r.use_persistent_data = True
S.view_settings.view_transform = "AgX"; S.view_settings.exposure = .95
if A.gpu:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; c.device = "GPU"
if A.blend: bpy.ops.wm.save_as_mainfile(filepath=A.blend)
fs = range(0, N + 1) if A.frames == "all" else map(int, A.frames.split(","))
r.image_settings.file_format = "PNG"
for f in fs: S.frame_set(f); r.filepath = f"{A.out}/{f:04d}.png"; bpy.ops.render.render(write_still=True)

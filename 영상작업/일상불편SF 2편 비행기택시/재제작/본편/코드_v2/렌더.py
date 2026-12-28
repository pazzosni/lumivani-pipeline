# -*- coding: utf-8 -*-
"""Cycles 렌더. blender_bpy 파이썬으로: 렌더.py 컷 프레임들(0,40,80|all) 출력폴더 [--w 720] [--s 128] [--full] [--cpu]
기본은 배경이 투명한 RGBA(땅은 그림자만). --full은 임시 땅까지 그린다."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import argparse, math, random, time as TM; T_0 = TM.time()
from 입체 import *
import bpy, bmesh
from mathutils import Vector as V, Matrix as M
ap = argparse.ArgumentParser(); ap.add_argument("cut"); ap.add_argument("fr"); ap.add_argument("out"); ap.add_argument("--w", type=int, default=720); ap.add_argument("--s", type=int, default=128); ap.add_argument("--full", action="store_true"); ap.add_argument("--cpu", action="store_true"); ap.add_argument("--box", default=""); ap.add_argument("--hide", default=""); ap.add_argument("--exp", type=float, default=.3); ap.add_argument("--mod", default="1,0")
A = ap.parse_args(); K = A.cut; SHIFT = {"4b": 110, "6a": 60, "3a": 70, "3b": 70, "2": 40}; W = A.w; H = W * 16 // 9
bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; SC.render.fps = 30
# ── 재질 ─────────────────────────────
class N:
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes["Principled BSDF"]
    def n(s, k, inp=(), **a):
        x = s.t.nodes.new("ShaderNode" + k)
        for q, v in a.items(): setattr(x, q, v)
        for q, v in (inp.items() if isinstance(inp, dict) else enumerate(inp)):
            if v is None: continue
            if hasattr(v, "is_output"): s.t.links.new(v, x.inputs[q])
            else: x.inputs[q].default_value = v
        return x
    def ma(s, op, a, b=None, clamp=False): return s.n("Math", (a, b), operation=op, use_clamp=clamp).outputs[0]
    def mix(s, f, a, b, bt="MIX"): x = s.n("MixRGB", (f, a, b), blend_type=bt); return x.outputs[0]
    def noise(s, co, sc, det=6, ro=.6): return s.n("TexNoise", {"Vector": co, "Scale": sc, "Detail": det, "Roughness": ro}).outputs[0]
    def ramp(s, x, a, b): return s.n("MapRange", {0: x, 1: a, 2: b, 3: 0., 4: 1.}).outputs[0]
    def set(s, **k):
        for q, v in k.items():
            q = q.replace("_", " ")
            if hasattr(v, "is_output"): s.t.links.new(v, s.b.inputs[q])
            else: s.b.inputs[q].default_value = v
    def bump(s, hs, base=None):
        nr = base
        for h, st, di in hs: x = s.n("Bump", {"Height": h, "Strength": st, "Distance": di, **({"Normal": nr} if nr else {})}); nr = x.outputs[0]
        s.t.links.new(nr, s.b.inputs["Normal"])
def rgb(*c): return (*c, 1)
TEX = bpy.data.images.load(os.path.join(ROOT, "_작업_v2", "자국.png")); TEX.colorspace_settings.name = "Non-Color"
EM = {}
for k in ("cabin", "door"): EM[k] = bpy.data.objects.new("root_" + k, None); SC.collection.objects.link(EM[k])
def paint(name, root, base=(.74, .72, .65), voff=.02):
    q = N(name); co = q.n("TexCoord", object=EM[root]).outputs["Object"]; mp = q.n("Mapping", {"Vector": co, "Location": (.25, .75, voff), "Scale": (1 / 8.8,) * 3}).outputs[0]
    if root == "cabin":     # 끝면은 y를, 옆면은 x를 쓴다(상자 투영)
        pass
    im = q.n("TexImage", {"Vector": mp}, image=TEX, projection="BOX", projection_blend=.12, interpolation="Cubic"); sp = q.n("SeparateColor", (im.outputs[0],)); ru, ch, di = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    a = q.noise(co, 1.3, 5); f = q.noise(co, 55, 6, .7); c = q.mix(q.ramp(a, .35, .7), rgb(*base), rgb(*(v * .86 for v in base)))
    ao = q.n("AmbientOcclusion", {"Distance": .09}, samples=6).outputs["AO"]; cr = q.ma("MULTIPLY", q.ma("SUBTRACT", 1., ao), 1.5, True)
    d2 = q.ma("ADD", q.ma("MULTIPLY", di, .62), q.ma("MULTIPLY", cr, q.ramp(f, .3, .6)), True); c = q.mix(d2, c, rgb(.21, .185, .145)); c = q.mix(q.ma("MULTIPLY", ru, .92), c, rgb(.23, .095, .035)); met = q.mix(q.ramp(f, .42, .58), rgb(.10, .055, .035), rgb(.20, .19, .18)); c = q.mix(ch, c, met)
    q.set(Base_Color=c, Roughness=q.ma("ADD", q.ma("MULTIPLY", q.noise(co, 7, 8, .7), .42), q.ma("MULTIPLY", q.ma("MAXIMUM", ch, d2), .35)), Coat_Weight=.35, Coat_Roughness=.12); q.b.inputs["Specular IOR Level"].default_value = .55
    q.bump(((q.noise(co, 1.7, 2, .4), 1., .030), (q.noise(co, 5.5, 2, .5), 1., .0045), (q.noise(co, 420, 2), .10, .0006), (q.ma("SUBTRACT", 1., ch), .7, .0009))); return q.m
def worn(name, col, rough=.5, met=0., wear=.5, rust=.3, sc=9, chip=(.17, .165, .16)):
    """칠한 쇠·맨 쇠·녹슨 쇠: 모서리가 닳고 기름때와 녹이 있다"""
    q = N(name); co = q.n("TexCoord").outputs["Object"]; oi = q.n("ObjectInfo").outputs["Random"]; co = q.n("VectorMath", {0: co, 1: q.n("CombineXYZ", (q.ma("MULTIPLY", oi, 40.), oi, oi)).outputs[0]}, operation="ADD").outputs[0]
    a, f, g = q.noise(co, sc * .5, 6, .65), q.noise(co, sc * 4, 8, .72), q.noise(co, sc * 1.7, 7, .7); pt = q.n("NewGeometry").outputs["Pointiness"]; ed = q.ramp(pt, .52, .60); bv = q.n("Bevel", {"Radius": .010}, samples=6).outputs[0]; be = q.n("VectorMath", {0: bv, 1: q.n("NewGeometry").outputs["Normal"]}, operation="DOT_PRODUCT").outputs["Value"]; ed = q.ma("MAXIMUM", ed, q.ramp(q.ma("SUBTRACT", 1., be), .01, .07)); ed = q.ma("MULTIPLY", ed, q.ramp(f, .40, .60)); ch = q.ma("MULTIPLY", q.ma("MAXIMUM", ed, q.ramp(f, .70, .73)), wear * 1.6, True)
    c = q.mix(q.ramp(a, .3, .7), rgb(*col), rgb(*(v * .68 for v in col))); c = q.mix(ch, c, rgb(*chip)); r = q.ma("MULTIPLY", q.ramp(g, .66 - .38 * rust, .80 - .30 * rust), min(1., rust * 1.5)); rc = q.mix(q.ramp(f, .35, .65), rgb(.050, .026, .018), rgb(.17, .080, .040)); c = q.mix(r, c, rc)
    ao = q.n("AmbientOcclusion", {"Distance": .06}, samples=6).outputs["AO"]; c = q.mix(q.ma("MULTIPLY", q.ma("SUBTRACT", 1., ao), .9), c, rgb(.025, .022, .018))
    q.set(Base_Color=c, Metallic=q.ma("MULTIPLY", q.ma("MAXIMUM", met, q.ma("MULTIPLY", ch, .8)), q.ma("SUBTRACT", 1., r)), Roughness=q.ma("ADD", q.ma("ADD", rough - .16, q.ma("MULTIPLY", f, .30)), q.ma("MULTIPLY", r, .35), True)); q.bump(((q.noise(co, 3, 2), .6, .008), (f, .35, .0018), (r, .5, .0015))); return q.m
def glass():
    q = N("glass"); co = q.n("TexCoord").outputs["Object"]; tr = q.n("BsdfTransparent", (rgb(.50, .53, .52),)).outputs[0]; gl = q.n("BsdfGlossy", {"Color": rgb(1, 1, 1), "Roughness": .03}); bp = q.n("Bump", {"Height": q.noise(co, 1.1, 1), "Strength": .5, "Distance": .02}); q.t.links.new(bp.outputs[0], gl.inputs["Normal"])
    fr = q.n("Fresnel", {"IOR": 2.4}).outputs[0]; mx = q.n("MixShader", (fr, tr, gl.outputs[0])).outputs[0]; du = q.n("BsdfDiffuse", (rgb(.35, .33, .29),)).outputs[0]; dd = q.ma("MULTIPLY", q.ramp(q.noise(co, 3.5, 7, .7), .38, .85), .30); q.t.links.new(q.n("MixShader", (dd, mx, du)).outputs[0], q.t.nodes["Material Output"].inputs[0]); return q.m
def rubber():
    q = N("rubber"); co = q.n("TexCoord").outputs["Object"]; a = q.noise(co, 6, 8, .7); q.set(Base_Color=q.mix(q.ramp(a, .45, .8), rgb(.013, .013, .014), rgb(.075, .070, .062)), Roughness=q.ma("ADD", .42, q.ma("MULTIPLY", a, .4))); q.bump(((q.noise(co, 90, 4), .25, .001), (a, .4, .004))); return q.m
def disc():
    q = N("disc"); co = q.n("TexCoord").outputs["Object"]; r = q.n("VectorMath", {0: co}, operation="LENGTH").outputs["Value"]     # 흐린 회전날개: 줄무늬 없이 안쪽이 조금 진하고 끝으로 갈수록 옅다
    al = q.ma("ADD", .13, q.ma("MULTIPLY", q.ma("SUBTRACT", 1., r), .34)); al = q.ma("MULTIPLY", al, q.n("MapRange", {0: r, 1: 1., 2: .74, 3: 0., 4: 1.}, interpolation_type="SMOOTHSTEP").outputs[0]); al = q.ma("MULTIPLY", al, q.ramp(r, .05, .12)); d = q.n("BsdfDiffuse", (rgb(.10, .10, .105),)).outputs[0]; q.t.links.new(q.n("MixShader", (al, q.n("BsdfTransparent").outputs[0], d)).outputs[0], q.t.nodes["Material Output"].inputs[0]); return q.m
def cable():
    q = N("cable"); co = q.n("TexCoord").outputs["Generated"]; g = q.n("TexCoord").outputs["Object"]; sx = q.n("SeparateXYZ", (g,)).outputs; an = q.ma("ARCTAN2", sx[1], sx[0]); w = q.ma("SINE", q.ma("ADD", q.ma("MULTIPLY", an, 6.), q.ma("MULTIPLY", sx[2], 260.))); q.set(Base_Color=rgb(.11, .105, .10), Metallic=.7, Roughness=.5); q.bump(((w, 1., .003),)); return q.m
def hull():          # 비행기 겉면: 판마다 조금씩 다른 흰 회색, 빗물 자국, 물결치는 얇은 판
    q = N("hull"); co = q.n("TexCoord").outputs["Object"]; sn = q.n("VectorMath", {0: co, 1: (1.1, .9, .72)}, operation="SNAP").outputs[0]; pn = q.n("TexWhiteNoise", (sn,)).outputs[0]; st = q.noise(q.n("Mapping", {"Vector": co, "Scale": (7., 7., .35)}).outputs[0], 1., 5); a, f = q.noise(co, .9, 6, .65), q.noise(co, 26, 8, .72)
    c = q.mix(pn, rgb(.46, .47, .46), rgb(.55, .56, .55)); d = q.ma("ADD", q.ma("MULTIPLY", q.ramp(st, .46, .72), .55), q.ma("MULTIPLY", q.ramp(a, .5, .75), .22), True); c = q.mix(d, c, rgb(.26, .24, .205)); ao = q.n("AmbientOcclusion", {"Distance": .10}, samples=6).outputs["AO"]; c = q.mix(q.ma("MULTIPLY", q.ma("SUBTRACT", 1., ao), .85), c, rgb(.07, .06, .05)); ch = q.ramp(f, .71, .73); c = q.mix(ch, c, rgb(.34, .34, .33))
    q.set(Base_Color=c, Roughness=q.ma("ADD", .24, q.ma("MULTIPLY", f, .28)), Coat_Weight=.25, Coat_Roughness=.15); q.bump(((q.noise(co, 1.5, 2, .4), 1., .028), (pn, .5, .002), (q.noise(co, 6, 2), .8, .004))); return q.m
MAT = {}
def mat(c):
    if c not in MAT:
        MAT[c] = {"paint": lambda: paint("paint", "cabin"), "door": lambda: paint("doorp", "door", voff=.32), "glass": glass, "rubber": rubber, "disc": disc, "cable": cable, "floor": lambda: worn("floor", (.16, .11, .07), .7, 0, .2, 0, 4), "inner": lambda: worn("inner", (.52, .47, .36), .5, 0, .15, .05, 3), "clawg": lambda: worn("clawg", (.135, .14, .135), .36, .1, 1., .62, 17, (.30, .29, .28)), "hull": hull, "bayin": lambda: worn("bayin", (.23, .27, .22), .5, 0, .5, .12, 5) if K != "6b" else worn("bayin", (.36, .40, .34), .38, 0, .28, .30, 22), "cock": lambda: worn("cock", (.012, .014, .016), .10, 0, 0, 0, 3), "brick": lambda: worn("brick", (.17, .07, .045), .9, 0, 0, 0, 2), "white": lambda: worn("white", (.35, .36, .37), .3, 0, 0, 0, 2), "tree": lambda: worn("tree", (.045, .06, .025), .9, 0, 0, 0, 2), "zinc": lambda: worn("zinc", (.42, .42, .41), .42, .9, .2, .12, 14), "dark": lambda: worn("dark", (.05, .05, .052), .5, .5, .4, .1),
            WHITE: lambda: paint("paint", "cabin"), STEEL: lambda: worn("steel", (.30, .29, .275), .42, .92, .3, .28, 12), RUST: lambda: worn("rust", (.13, .085, .06), .75, .35, .4, .62, 14), BLK: rubber, GRAY: lambda: worn("gray", (.175, .178, .172), .36, 0, .8, .42, 4), GLASS: glass,
            (.50, .36, .06): lambda: worn("yel", (.62, .37, .025), .45, 0, .6, .15, 6)}.get(c, lambda: worn("c", c if isinstance(c, tuple) else (.3, .3, .3), .55, .25 if c == (.42, .41, .39) else 0, .3, .08, 8))()
    return MAT[c]
MAT[(.55, .40, .05)] = worn("pinhead", (.70, .42, .02), .45, 0, .5, .05, 20); MAT[(.42, .41, .39)] = worn("pin", (.55, .54, .52), .28, 1., .1, .02, 20); MAT[(.22, .21, .20)] = worn("hook", (.20, .19, .18), .42, .9, .5, .25, 16); MAT[(.62, .62, .62)] = worn("chrome", (.62, .62, .62), .20, 1., 0, 0, 8); MAT[(.50, .50, .50)] = worn("tube", (.32, .32, .32), .4, .6, .4, .1, 8); MAT[(.10, .19, .15)] = worn("seat", (.035, .115, .085), .5, 0, .1, 0, 6)
# ── 모양 ─────────────────────────────
def fin(bm, name, m, ang=32):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(ang)); me.materials.append(mat(m)); return me
def bxm(bm, h, r, c=(0, 0, 0), seg=3, rot=None):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=2); bmesh.ops.scale(b, vec=h, verts=b.verts); r = min(r, min(h) * .98)
    if r > 0: bmesh.ops.bevel(b, geom=b.edges[:], offset=r, segments=seg, affect="EDGES", profile=.5)
    if rot: bmesh.ops.transform(b, matrix=rot, verts=b.verts)
    bmesh.ops.translate(b, vec=c, verts=b.verts); t = bpy.data.meshes.new("t"); b.to_mesh(t); b.free(); bm.from_mesh(t); bpy.data.meshes.remove(t)
def cylm(bm, r, h, c=(0, 0, 0), ax="z", seg=48, b=.004):
    q = bmesh.new(); bmesh.ops.create_cone(q, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=2 * h)
    if b: bmesh.ops.bevel(q, geom=[e for e in q.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6 and abs(e.calc_face_angle(0)) > .8], offset=min(b, r * .4, h * .4), segments=2, affect="EDGES")
    if ax != "z": bmesh.ops.rotate(q, matrix=M.Rotation(math.pi / 2, 3, "Y" if ax == "x" else "X"), verts=q.verts)
    bmesh.ops.translate(q, vec=c, verts=q.verts); t = bpy.data.meshes.new("t"); q.to_mesh(t); q.free(); bm.from_mesh(t); bpy.data.meshes.remove(t)
def sweep(bm, pts, r, closed=False, seg=20):
    n = len(pts); R0 = []; up = None
    for i in range(n):
        t = (pts[(i + 1) % n if closed else min(i + 1, n - 1)] - pts[i - 1 if closed or i else 0]).normalized()
        if up is None: up = t.orthogonal().normalized()
        up = (up - t * up.dot(t)).normalized(); s = t.cross(up); R0.append([bm.verts.new(pts[i] + r * (math.cos(2 * math.pi * k / seg) * up + math.sin(2 * math.pi * k / seg) * s)) for k in range(seg)])
    for i in range(n if closed else n - 1):
        a, b = R0[i], R0[(i + 1) % n]; o = min(range(seg), key=lambda o: (a[0].co - b[o].co).length) if closed and i == n - 1 else 0
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1 + o) % seg], b[(k + o) % seg]))
    if not closed: bm.faces.new(R0[0]); bm.faces.new(R0[-1])
def rrect(hx, hz, r, n=8): return [(sx * (hx - r) + r * math.cos(a), sz * (hz - r) + r * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [math.radians(a0 + 90 * i / n) for i in range(n + 1)]]
def gasket(bm, c, hx, hz, r, prof, s=-1):          # 둥근 네모를 따라 도는 고무 테. prof = (안쪽으로 들어간 만큼, 튀어나온 만큼)
    L = [[bm.verts.new((c[0] + x, c[1] + s * o, c[2] + z)) for x, z in rrect(hx - i, hz - i, max(r - i, .01))] for i, o in prof]; n = len(L[0])
    for a, b in zip(L, L[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
def rivets(bm, pts, r=.0085):                     # pts = (자리, 바깥 방향)
    for p, d in pts:
        d = V(d); u = d.orthogonal().normalized(); w = d.cross(u); rg = []
        for rr, h in ((r, 0), (r * .92, r * .38), (r * .55, r * .62)): rg.append([bm.verts.new(V(p) + d * h + rr * (math.cos(a) * u + math.sin(a) * w)) for a in [2 * math.pi * k / 10 for k in range(10)]])
        for a, b in zip(rg, rg[1:]):
            for k in range(10): bm.faces.new((a[k], a[(k + 1) % 10], b[(k + 1) % 10], b[k]))
        bm.faces.new(rg[-1])
def link(me, name): o = bpy.data.objects.new(name, me); SC.collection.objects.link(o); return o
def boolean(me, cuts):
    o = link(me, "b"); cs = []
    for bm in cuts:
        t = bpy.data.meshes.new("c"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(t); bm.free(); c = link(t, "c"); cs.append(c); m = o.modifiers.new("x", "BOOLEAN"); m.object = c; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for c in cs + [o]: bpy.data.objects.remove(c)
    return r
def prism(hx, hz, r, c, y0, y1):
    bm = bmesh.new(); a, b = [[bm.verts.new((c[0] + x, y, c[1] + z)) for x, z in rrect(hx, hz, r)] for y in (y0, y1)]; n = len(a); bm.faces.new(a); bm.faces.new(b)
    for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    return bm
WINS = [(x, y) for x in (-1.36, 1.36) for y in (-1, 1)]
def body():
    """객실: 속이 빈 쇠 상자, 덧댄 띠, 대갈못, 둥근 창, 문 레일, 발판. 바닥이 z=0"""
    out = []; bm = bmesh.new(); bxm(bm, (2.1, 1, 1), .13, (0, 0, 1), 10); me = fin(bm, "shell", "paint", 40); inn = bmesh.new(); bxm(inn, (2.04, .94, .94), .08, (0, 0, 1), 4)
    cu = [inn, prism(.62, .86, .03, (0, .97), -1.3, -.7)] + [prism(.40, .36, .11, (x, 1.28), y * .7, y * 1.3) for x, y in WINS]; me = boolean(me, cu); me.set_sharp_from_angle(angle=math.radians(28)); me.materials.clear(); me.materials.append(mat("paint")); me.materials.append(mat("inner")); me.materials.append(mat("floor"))
    for p in me.polygons: c = p.center; p.material_index = (2 if c.z < .08 else 1) if abs(c.x) < 2.05 and abs(c.y) < .95 and .055 < c.z < 1.945 else 0
    out.append(me); bm = bmesh.new()
    for y in (-1, 1):
        for x in (-.80, .80, -1.93, 1.93): bxm(bm, (.024, .0035, .86), .003, (x, y * 1.001, 1.0), 2)
        for z in (.235, 1.855): bxm(bm, (1.95, .0035, .022), .003, (0, y * 1.0015, z), 2)
    for x in (-1, 1):
        for y in (-.84, .84): bxm(bm, (.0035, .022, .86), .003, (x * 2.101, y, 1.0), 2)
        for z in (.235, 1.855): bxm(bm, (.0035, .86, .022), .003, (x * 2.1015, 0, z), 2)
    for y in (-.84, .84): bxm(bm, (1.94, .022, .0035), .003, (0, y, 2.001), 2)
    for x in (-1.0, 1.0): bxm(bm, (.022, .86, .0035), .003, (x, 0, 2.0015), 2)
    P = []; rg = lambda a, b, d: [a + (b - a) * i / round((b - a) / d) for i in range(round((b - a) / d) + 1)]
    for y in (-1, 1):
        for x in (-.80, .80, -1.93, 1.93): P += [((x, y * 1.0045, z), (0, y, 0)) for z in rg(.19, 1.81, .115)]
        for z in (.235, 1.855): P += [((x, y * 1.005, z), (0, y, 0)) for x in rg(-1.85, 1.85, .125)]
    for x in (-1, 1):
        for y in (-.84, .84): P += [((x * 2.1045, y, z), (x, 0, 0)) for z in rg(.19, 1.81, .115)]
        for z in (.235, 1.855): P += [((x * 2.105, y, z), (x, 0, 0)) for y in rg(-.74, .74, .125)]
    for y in (-.84, .84): P += [((x, y, 2.0045), (0, 0, 1)) for x in rg(-1.88, 1.88, .125)]
    for x in (-1.0, 1.0): P += [((x, y, 2.005), (0, 0, 1)) for y in rg(-.72, .72, .12)]
    rivets(bm, P); out.append(fin(bm, "trim", "paint")); bm = bmesh.new()
    for x, y in WINS: gasket(bm, (x, y, 1.28), .465, .425, .16, ((0, -.002), (0, .016), (.006, .026), (.022, .031), (.040, .024), (.046, .018), (.054, .024), (.070, .022), (.080, .008), (.084, -.03)), y)
    bxm(bm, (2.13, 1.03, .09), .03, (0, 0, .06), 4); bxm(bm, (.66, .03, .89), .03, (0, -1.0, .97)) if False else None
    for x in (-.645, .645): bxm(bm, (.018, .03, .88), .012, (x, -1.012, .97))
    for z in (.095, 1.845): bxm(bm, (.65, .03, .018), .012, (0, -1.012, z))
    out.append(fin(bm, "rub", "rubber")); bm = bmesh.new()
    for x, y in WINS: bxm(bm, (.39, .003, .35), .002, (x, y * .985, 1.28), 1)
    out.append(fin(bm, "gl", "glass")); bm = bmesh.new(); bxm(bm, (1.36, .035, .008), .003, (.68, -1.06, 1.905)); bxm(bm, (1.36, .006, .03), .003, (.68, -1.092, 1.885)); bxm(bm, (.6, .13, .012), .006, (0, -1.16, .02))
    for x in (-.45, .45): bxm(bm, (.02, .10, .03), .004, (x, -1.12, -.015))
    for i in range(9): bxm(bm, (.56, .004, .004), .002, (0, -1.265 + i * .026, .034), 1)
    rivets(bm, [((x, -1.098, 1.885), (0, -1, 0)) for x in rg(-.6, 1.95, .28)], .012); out.append(fin(bm, "rail", STEEL)); return out
def door():
    out = []; bm = bmesh.new(); bxm(bm, (.625, .025, .855), .012, (0, -1.055, .97), 4)
    for x in (-.585, .585): bxm(bm, (.030, .0035, .82), .003, (x, -1.081, .97), 2)
    for z in (.16, .72, 1.78): bxm(bm, (.60, .0035, .030), .003, (0, -1.0815, z), 2)
    P = [((x, -1.0845, .16 + .115 * i), (0, -1, 0)) for x in (-.585, .585) for i in range(15)] + [((-.5 + .125 * i, -1.085, z), (0, -1, 0)) for z in (.16, .72, 1.78) for i in range(9)]; rivets(bm, P); out.append(fin(bm, "door", "door")); bm = bmesh.new()
    sweep(bm, [V(p) for p in ((-.5, -1.08, .80), (-.5, -1.125, .805), (-.5, -1.14, .83), (-.5, -1.142, .95), (-.5, -1.14, 1.07), (-.5, -1.125, 1.095), (-.5, -1.08, 1.10))], .013, seg=14)
    for z in (.80, 1.10): bxm(bm, (.03, .004, .035), .003, (-.5, -1.083, z))
    out.append(fin(bm, "hd", "dark")); bm = bmesh.new()
    for x in (-.42, .42): bxm(bm, (.05, .012, .06), .004, (x, -1.094, 1.80)); cylm(bm, .032, .012, (x, -1.105, 1.862), "y", 24)
    out.append(fin(bm, "hang", STEEL)); bm = bmesh.new()
    for x in (-.632, .632): bxm(bm, (.012, .030, .855), .010, (x, -1.05, .97))
    bxm(bm, (.63, .028, .012), .010, (0, -1.05, .11)); out.append(fin(bm, "dr", "rubber")); return out
def craftx():
    """기체에 덧붙는 볼트·이음판·전선·기름통. 뼈대 가운데가 원점"""
    out = []; bm = bmesh.new(); L = math.hypot(1.95, 2.45); P = []
    for i in (-1, 1):
        for j in (-1, 1):
            d = V((i * 2.45, j * 1.95, 0)) / L; s = V((-d.y, d.x, 0)); a = math.atan2(d.y, d.x)
            for t in (.98, 1.9, 2.72): bxm(bm, (.035, .098, .118), .006, tuple(d * t + V((0, 0, .04))), 2, M.Rotation(a, 4, "Z"))
            for t in (1.05, 1.12, 1.19): P += [(tuple(d * t + s * (k * .091) + V((0, 0, z))), tuple(s * k)) for k in (-1, 1) for z in (-.02, .10)] + [(tuple(d * t + s * k * .05 + V((0, 0, -.071))), (0, 0, -1)) for k in (-1, 1)]
            P += [((i * 2.45 + .205 * math.cos(q), j * 1.95 + .205 * math.sin(q), .28), (math.cos(q), math.sin(q), 0)) for q in [k * math.pi / 4 for k in range(8)]]
        P += [((i * 1.002, y, z), (i, 0, 0)) for y in (-.4, -.2, 0, .2, .4) for z in (-.15, .15)] + [((x, i * .552, z), (0, i, 0)) for x in (-.85, -.6, -.3, 0, .3, .6, .85) for z in (-.15, .15)]
    P += [((x, y, -.222), (0, 0, -1)) for x in (-.88, -.5, 0, .5, .88) for y in (-.44, .44)] + [((x, y, -.222), (0, 0, -1)) for x in (-.88, .88) for y in (-.2, .2)]
    bxm(bm, (.42, .30, .008), .003, (.28, 0, -.224), 2); bxm(bm, (.16, .20, .03), .01, (-.55, .05, -.235)); rivets(bm, P, .014); out.append(fin(bm, "cx", GRAY)); bm = bmesh.new()
    for i in (-1, 1):
        for j in (-1, 1):
            d = V((i * 2.45, j * 1.95, 0)) / L; s = V((-d.y, d.x, 0)); sweep(bm, [d * t + s * (.045 + .01 * math.sin(t * 9)) + V((0, 0, -.082 - .012 * abs(math.sin(t * 4.5)))) for t in [.7 + k * .09 for k in range(27)]], .011, seg=10)
            for k in range(8): q = k * math.pi / 4; bxm(bm, (.004, .035, .15), .002, (i * 2.45 + .215 * math.cos(q + .39), j * 1.95 + .215 * math.sin(q + .39), .10), 1, M.Rotation(q + .39 + math.pi / 2, 4, "Z"))
    out.append(fin(bm, "wire", "dark")); return out
def helix(R0, r, n, h):
    bm = bmesh.new(); m = 18 * n; sweep(bm, [V((R0 * math.cos(2 * math.pi * n * i / m), R0 * math.sin(2 * math.pi * n * i / m), h * (2 * i / m - 1))) for i in range(m + 1)], r, seg=14); return bm
def build(o):
    k, d, c = o[0], o[1], o[2]
    if o[6] == "claw" and c == GRAY: c = "clawg"
    if k == "body": return body()
    if k == "door": return door()
    if k == "craftx": return craftx()
    if k == "plane": import 비행기; return 비행기.make(globals())
    bm = bmesh.new()
    if k == "box": bxm(bm, d[:3], max(d[3], .004), seg=4)
    elif k == "cyl": cylm(bm, d[0], d[1])
    elif k == "cap": cylm(bm, d[0], .5, (0, 0, .5), b=0, seg=24); c = "cable" if d[0] < .02 else c
    elif k in ("torx", "tory"):
        R0, r, a, w = d; full = w >= 3.1; n = 72 if full else 40; L = [a - w + 2 * w * i / (n if full else n - 1) for i in range(n)]; L = [V((R0 * math.cos(q), 0, R0 * math.sin(q))) if k == "tory" else V((0, R0 * math.cos(q), R0 * math.sin(q))) for q in L]; sweep(bm, L, r, full)
    elif k == "coil": bm = helix(d[0], d[1], int(d[2]), o[7])
    elif k == "fn": return []
    return [fin(bm, k, c)]
def mtx(o, o0):
    m = M(o[4].tolist()).to_4x4(); m.translation = V(o[3])
    if o[0] == "cap": v = V(o[7]); m = M.Translation(V(o[3])) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4() @ M.Diagonal((1, 1, v.length, 1))
    if o[0] == "cyl": m = m @ M.Diagonal((1, 1, o[1][1] / o0[1][1], 1))      # 길이가 변하는 유압 기둥
    if o[0] == "coil": m = m @ M.Diagonal((1, 1, o[7] / o0[7], 1))
    return m
pose = POSE[K]; NF_ = 57 if K == "3b" else 81; FR = list(range(NF_)) if A.fr == "all" else [f for f in range(NF_) if f % int(A.fr[1:].split("/")[1]) == int(A.fr[1:].split("/")[0])] if A.fr[0] == "m" else list(map(int, A.fr.split(",")))
s0 = pose(0); OB = []; hide = [h for h in A.hide.split(",") if h]
for i, o in enumerate(s0.o):
    for me in build(o):
        ob = link(me, "%s_%d_%s" % (o[6], i, o[0])); ob.rotation_mode = "QUATERNION"; OB.append((i, ob))
        if o[6] in hide: ob.is_holdout = True
DS = []
for n, (c, r) in enumerate(s0.disc):
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=96, radius=1); me = bpy.data.meshes.new("disc"); bm.to_mesh(me); bm.free(); me.materials.append(mat("disc")); o = link(me, "disc"); o.scale = (r, r, r); DS.append((n, o)); o.visible_shadow = False
bi = [i for i, o in enumerate(s0.o) if o[0] == "body"][0]; di = [i for i, o in enumerate(s0.o) if o[0] == "door"][0]
print("모양 다 만듦 %.0f초" % (TM.time() - T_0), flush=True)
need = sorted({g for f in FR for g in (f - 1, f, f + 1)}); prev = {}
for f in need:
    s = pose(f)
    for i, ob in OB:
        ob.matrix_world = mtx(s.o[i], s0.o[i]); q = ob.rotation_quaternion.copy()
        if ob.name in prev and prev[ob.name].dot(q) < 0: q = -q; ob.rotation_quaternion = q
        prev[ob.name] = q
        for p in ("location", "rotation_quaternion", "scale"): ob.keyframe_insert(p, frame=f)
    for n, ob in DS: ob.location = s.disc[n][0]; ob.keyframe_insert("location", frame=f)
    for k, i in (("cabin", bi), ("door", di)): EM[k].location = s.o[i][3]; EM[k].keyframe_insert("location", frame=f)
for a in bpy.data.actions:
    try: cs = [c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
    except AttributeError: cs = a.fcurves
    for c in cs:
        for kp in c.keyframe_points: kp.interpolation = "LINEAR"
# ── 날개 바람에 밀려나는 낙엽 (v1 낙엽.py와 같은 시작 시각) ─────────────
if K in ("2", "4b"):
    t0 = {"2": 12, "4b": 16}[K]; RN = np.random.default_rng(12); LM = []
    for col in ((.34, .16, .045), (.22, .10, .035), (.40, .25, .07), (.17, .12, .06)):
        q = N("leaf"); co = q.n("TexCoord").outputs["Object"]; q.set(Base_Color=q.mix(q.noise(co, 1.5, 4), rgb(*col), rgb(*(v * .5 for v in col))), Roughness=.6); LM.append(q.m)
    k = 0
    while k < 110:
        a = RN.uniform(0, 2 * math.pi); d = RN.uniform(1.6, 6.5); x, y = d * math.cos(a) * 1.15, d * math.sin(a); s, a0, wv, v, dl, hz, hf, ci, sw = RN.uniform(.022, .042), RN.uniform(0, 6.28), RN.uniform(-9, 9), RN.uniform(1.2, 3.0), RN.uniform(0, 44), RN.uniform(.04, .32), RN.uniform(1.3, 2.6), int(RN.integers(0, 4)), RN.uniform(-.5, .5)
        if not (y < -1.25 or x < -2.4) or y > 3: continue
        k += 1; bm = bmesh.new(); out = [(1.25, 0), (.8, .22), (.45, .55), (.15, .38), (-.25, .62), (-.55, .28), (-1, .05), (-.55, -.3), (-.3, -.6), (.1, -.36), (.5, -.5), (.85, -.2)]; cu = RN.uniform(.15, .45); vs = [bm.verts.new((u, w_, cu * (u * u * .5 + w_ * w_))) for u, w_ in out]; c0 = bm.verts.new((0, 0, 0))
        for i in range(12): bm.faces.new((c0, vs[i], vs[(i + 1) % 12]))
        me = bpy.data.meshes.new("leaf"); bm.to_mesh(me); bm.free(); me.materials.append(LM[ci]); ob = link(me, "leaf"); ob.scale = (s,) * 3; rr = math.hypot(x, y)
        for f in need:
            tt = max(f - t0 - dl - 1.6 * rr, 0) / 30; D = v * (1 - math.exp(-1.5 * tt)) / 1.5 * min(1, tt * 3) ** .5; dx, dy = x / rr, y / rr; sp = math.exp(-.9 * tt) * min(1, tt * 4); ob.location = (x + dx * D - dy * sw * D, y + dy * D + dx * sw * D, .006 + hz * abs(math.sin(hf * tt * 2.2)) * sp); ob.rotation_euler = (math.sin(5 * tt + a0) * .9 * min(1, tt * 5) * sp, .1, a0 + wv * tt * math.exp(-.9 * tt)); ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)
        for l in ob.animation_data.action.layers:
            for st in l.strips:
                for b in st.channelbags:
                    for cv_ in b.fcurves:
                        for kp in cv_.keyframe_points: kp.interpolation = "LINEAR"
if K[0] in "38":       # 천장 등
    al = bpy.data.lights.new("in", "AREA"); al.shape = "RECTANGLE"; al.size, al.size_y = 1.6, .25; al.energy = 38; al.color = (1, .95, .86); lo = link(al, "in"); lo.location = (0, .15, .47 + 1.90)
# ── 땅, 하늘, 카메라 ─────────────────────────────
bpy.ops.mesh.primitive_plane_add(size=400); GR = bpy.context.object; GR.data.materials.append(worn("ground", (.15, .15, .152) if K[0] not in "68" else (.33, .325, .31) if K[0] == "6" else (.50, .42, .30), .75, 0, 0, 0, .6))
if not A.full: GR.is_shadow_catcher = True
w = bpy.data.worlds.new("w"); SC.world = w; w.use_nodes = True; q = N("tmp"); q.t = w.node_tree; co = q.n("TexCoord").outputs["Generated"]; sx = q.n("SeparateXYZ", (co,)).outputs
z = sx[2]; cl = q.noise(co, 2.6, 7, .55); up = q.ma("ADD", .62, q.ma("MULTIPLY", q.ma("MAXIMUM", z, 0.), 1.1)); sky = q.ma("MULTIPLY", up, q.ma("ADD", .55, q.ma("MULTIPLY", cl, .9))); side = q.n("VectorMath", {0: co, 1: (-.45, -.55, .70)}, operation="DOT_PRODUCT").outputs["Value"]; sky = q.ma("ADD", sky, q.ma("MULTIPLY", q.ma("POWER", q.ma("MAXIMUM", side, 0.), 5.), 1.3))
hz = q.ma("ADD", -.3 if K[0] == "8" else .05 if K[0] == "6" else .10, q.ma("MULTIPLY", q.noise(co, 5., 3), .22 if K[0] != "6" else .08)); fa = q.ramp(q.ma("SUBTRACT", hz, z), -.004, .006); tr = q.mix(q.ramp(q.noise(co, 7., 1), .45, .55), rgb(.055, .075, .035), rgb(.16, .075, .05)) if K[0] != "6" else rgb(.06, .08, .045)
sc = q.mix(1., rgb(.94, .975, 1.03), q.n("CombineXYZ", (sky, sky, sky)).outputs[0], "MULTIPLY"); q.t.links.new(q.mix(fa, sc, tr), q.t.nodes["Background"].inputs[0]); q.t.nodes["Background"].inputs[1].default_value = 1.25
# 카메라 뒤쪽 풍경(집, 나무): 화면에는 안 보이고 유리·페인트에 비치고 빛을 가린다
bm = bmesh.new(); RR = random.Random(5)
if K[0] not in "68":
    for i in range(5): x = -26 + i * 11.5; bxm(bm, (4.6, 3, 2.8), 0, (x, -19, 2.8)); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=6.2, radius2=.6, depth=2.8, matrix=M.Translation((x, -19, 7)) @ M.Rotation(math.pi / 4, 4, "Z")); bxm(bm, (.4, .4, 1.2), 0, (x + 2, -19, 8.2))
    me = fin(bm, "refl", "brick"); bm = bmesh.new()
    for i in range(5):
        for dx in (-2.4, 0, 2.4):
            for zz in (1.6, 4.1): bxm(bm, (.6, .05, .75), 0, (-26 + i * 11.5 + dx, -15.95, zz))
    m2 = fin(bm, "refw", "white")
else: bxm(bm, (60, 3, 1.6), 0, (0, -70, 1.6)); me = fin(bm, "refl", "tree"); m2 = None
bm = bmesh.new()
for i in range(9 if K[0] not in "68" else 0):
    x = -31 + i * 7.6 + RR.uniform(-1, 1)
    for _ in range(420): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=RR.uniform(.06, .26), matrix=M.Translation((x + RR.gauss(0, 1.15), -13 + RR.gauss(0, .8), 5.2 + RR.gauss(0, 1.25))))
    bxm(bm, (.15, .15, 2.4), 0, (x, -13, 2.4))
m3 = fin(bm, "tr", "tree") if K[0] not in "68" else None
for me in (me, m2, m3):
    if me: ob = link(me, "back"); ob.visible_camera = False; ob.visible_shadow = True
if K == "6b":            # 갈고리 쪽으로 더 가까이. 칸 안에 바닥에서 되비친 빛을 조금 넣는다
    CAM[K] = dict(eye=(-.60, -2.05, FB + 2.46), look=(-1.775, -.80, FB + 2.30), hfov=30)
    al = bpy.data.lights.new("fill", "AREA"); al.shape = "RECTANGLE"; al.size, al.size_y = 1.6, 1.0; al.energy = 10; al.color = (1, .97, .92); lo = link(al, "fill"); lo.location = (-.3, -2.6, FB + 1.9); lo.rotation_euler = (V((-1.9, -.2, FB + 2.3)) - V(lo.location)).to_track_quat("-Z", "Y").to_euler(); lo.visible_camera = False
c = CAM[K]; cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); SC.collection.objects.link(cam); SC.camera = cam; cam.location = c["eye"]; cam.rotation_euler = (V(c["look"]) - V(c["eye"])).to_track_quat("-Z", "Y").to_euler(); cd.sensor_fit = "HORIZONTAL"; cd.angle = math.radians(c["hfov"]); cd.clip_end = 1000; cd.shift_y = SHIFT.get(K, 0) / 720
fo = {"4a": (-1.8, -.78, 2.75), "6b": (-1.8, -.78, FB + 2.2)}.get(K); cd.dof.use_dof = True; cd.dof.focus_distance = (V(fo) - V(c["eye"])).length if fo else (V((-1.6, -1, 1.3)) - V(c["eye"])).length; cd.dof.aperture_fstop = 5.6 if fo else 4.
if fo: cd.dof.aperture_fstop = 4.
R = SC.render; R.engine = "CYCLES"; CY = SC.cycles; CY.samples = A.s; CY.use_adaptive_sampling = True; CY.adaptive_threshold = .02; CY.use_denoising = True; CY.max_bounces = 6; CY.transparent_max_bounces = 16; CY.caustics_reflective = CY.caustics_refractive = False; CY.sample_clamp_indirect = 4
if not A.cpu:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type == "OPTIX"
    CY.device = "GPU"; CY.denoiser = "OPTIX"
else: CY.denoiser = "OPENIMAGEDENOISE"
R.resolution_x, R.resolution_y = W, H; R.film_transparent = not A.full; R.use_motion_blur = True; R.motion_blur_shutter = .5; R.use_persistent_data = True; R.image_settings.file_format = "PNG"; R.image_settings.color_mode = "RGB" if A.full else "RGBA"; R.image_settings.color_depth = "8"; R.image_settings.compression = 20; CY.filter_width = 1.6
if A.box: bx = [float(v) for v in A.box.split(",")]; R.use_border = True; R.use_crop_to_border = False; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = bx[0]/W, bx[1]/W, 1-bx[3]/H, 1-bx[2]/H      # 이 네모만 그림
SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; SC.view_settings.exposure = A.exp + (.45 if K == "6b" else 0)
os.makedirs(A.out, exist_ok=True); import time
for f in FR:
    p = os.path.abspath(os.path.join(A.out, "%03d.png" % f))
    if os.path.exists(p) and A.fr in ("all",) or (A.fr[0] == "m" and os.path.exists(p)): continue
    t = time.time(); SC.frame_set(f); R.filepath = p; bpy.ops.render.render(write_still=True); print("그림", K, f, "%.1f초" % (time.time() - t), flush=True)

# -*- coding: utf-8 -*-
"""비행기(실제 기종이 아님). v1과 크기·자리가 같다: 옆구리 아래가 객실 크기로 비어 있고 머리는 +x"""
import math
def make(g):
    globals().update({k: v for k, v in g.items() if not k.startswith("__")}); Z0 = FB + 1.95; out = []
    def sec(x):
        k = min(max((x - 3.4) / 3.0, 0), 1); t = min(max((-x - 5.5) / 7.5, 0), 1); return 1 - .62 * k ** 2 - .72 * t, -.55 * k ** 2 + 1.1 * t
    def ring(x, sh=0., pull=1.):
        sc, zc = sec(x); hy, hz, r = 1.32 * sc * pull - sh, 1.95 * sc * pull - sh, max(.85 * sc * pull - sh, .05); return [(x, a, zc + b) for a, b in rrect(hy, hz, r, 22)]
    def loft(xs, sh=0., nose=True):
        bm = bmesh.new(); L = [ring(x, sh) for x in xs]
        if nose and not sh: L += [ring(6.4 + .62 * math.sin(a), 0, math.cos(a)) for a in [math.pi / 2 * i / 12 for i in range(1, 12)]]; L = [[(6.4 + (p[0] if i < len(xs) else p[0]) - 6.4, p[1], p[2]) for p in l] for i, l in enumerate(L)]
        V_ = []
        for l in L:                        # 납작한 옆면에도 점을 넣어 촘촘하게
            q = []; n = len(l)
            for i in range(n):
                a, b = V(l[i]), V(l[(i + 1) % n]); m = max(1, int(1 + 11 * ((i % 23) == 22))); q += [a.lerp(b, j / m) for j in range(m)]
            V_.append([bm.verts.new(p) for p in q])
        for a, b in zip(V_, V_[1:]):
            for i in range(len(a)): bm.faces.new((a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]))
        bm.faces.new(V_[0]); bm.faces.new(V_[-1]); return bm
    fx = lambda bm: bmesh.ops.translate(bm, vec=(0, 0, Z0), verts=bm.verts)
    xs = [-13 + .5 * i for i in range(33)] + [3.4 + .06 * i for i in range(51)]; bm = loft(xs); fx(bm); me = fin(bm, "hull", "hull", 50)
    bay = bmesh.new(); bxm(bay, (2.24, 3, 1.38), .05, (0, 0, FB + 1.2)); me = boolean(me, [bay]); me.set_sharp_from_angle(angle=math.radians(35)); me.materials.clear(); [me.materials.append(mat(m)) for m in ("hull", "bayin", "cock")]
    for p in me.polygons:
        c = p.center; z = c.z - Z0; sc, zc = sec(c.x)
        if abs(c.x) < 2.27 and z < .66 and abs(c.y) < 1.31 and abs(p.normal.y) < .5: p.material_index = 1
        elif 4.55 < c.x < 5.85 and .20 < z < .78 and ((c.x - 4.55) / .44) % 1 > .12: p.material_index = 2
    out.append(me)
    # 이음 띠, 대갈못
    bm = bmesh.new(); P = []
    for x in [-9.9 + 1.1 * i for i in range(14)] + [-2.42, 2.42]:
        sc, zc = sec(x); inb = abs(x) < 2.4; l = ring(x); n = len(l)
        for i in range(n):
            a, b = V(l[i]), V(l[(i + 1) % n]); d = (b - a).length
            for j in range(max(1, int(d / .06))):
                p = a.lerp(b, j / max(1, int(d / .06))); no = V((0, a.y if abs(a.y - b.y) < 1e-6 or True else 0, 0)); e = (b - a).normalized(); no = V((0, e.z, -e.y))
                if no.dot(V((0, p.y, p.z - zc))) < 0: no = -no
                if inb and p.z < .72: continue
                if d < .06 and i % 2: continue
                for s_ in (-.028, .028): P.append(((p.x + s_, p.y, p.z + Z0), tuple(no)))
    for z in (-1.05, -.35, .30, 1.05):
        for x in [-9.9 + .075 * i for i in range(190)]:
            if abs(x) < 2.42 and z < .70: continue
            sc, zc = sec(x)
            if abs(z - zc) < 1.1 * sc: P += [((x, y * 1.32 * sc, z + Z0), (0, y, 0)) for y in (-1, 1)]
    P += [((x * 2.42, y * 1.32, Z0 - 1.05 + .07 * i), (0, y, 0)) for x in (-1, 1) for y in (-1, 1) for i in range(26)] + [((-2.4 + .07 * i, y * 1.32, Z0 + z), (0, y, 0)) for y in (-1, 1) for i in range(69) for z in (.76, .86)]
    P = [q for q in P if not any(abs(q[0][0] - x) < .235 and abs(q[0][2] - Z0 - .70) < .30 for x in (-9, -7.6, -6.2, -4.8, -3.4, 3.1)) and not (4.5 < q[0][0] < 5.9 and .15 < q[0][2] - Z0 < .82)]; rivets(bm, P, .0075)
    # 날개: 앞뒤가 둥근 단면, 옆으로 길게
    prof = [(1.0, 0), (.97, .10), (.85, .28), (.6, .50), (.3, .56), (0, .46), (-.4, .27), (-.8, .10), (-1.0, .02), (-1.0, -.02), (-.8, -.06), (-.4, -.14), (0, -.22), (.3, -.27), (.6, -.27), (.85, -.18), (.97, -.08)]; zw = Z0 + 1.97 + .10; w = bmesh.new(); L = []
    for y in [-16 + i for i in range(33)]:
        c = 1.6 * (1 - .012 * max(abs(y) - 3, 0)); L.append([w.verts.new((-1.2 + u * c, y, zw + v * .62 * c / 1.6 + .012 * abs(y))) for u, v in prof])
    for a, b in zip(L, L[1:]):
        for i in range(len(a)): w.faces.new((a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]))
    w.faces.new(L[0]); w.faces.new(L[-1]); out.append(fin(w, "wing", "hull", 25))
    def under(u):
        for (u0, v0), (u1, v1) in zip(prof[9:], prof[10:]):
            if u0 <= u <= u1: return v0 + (v1 - v0) * (u - u0) / (u1 - u0)
        return -.08
    Q = []; at = lambda u, y: (-1.2 + u * 1.6 * (1 - .012 * max(abs(y) - 3, 0)), y, zw + under(u) * .62 + .012 * abs(y) - .001)
    for y in [-14 + .7 * i for i in range(19)]: Q += [(at(-.95 + .047 * j, y), (0, 0, -1)) for j in range(40)]
    for u in (-.42, -.38, .1, .55, .8): Q += [(at(u, -14 + .075 * j), (0, 0, -1)) for j in range(170)]
    rivets(bm, Q, .0105)
    for y in (-13, -9.8, -6.3, -2.8):           # 뒷날개 경첩 덮개
        x, _, z = at(-.55, y); bxm(bm, (.55, .055, .085), .05, (x - .05, y, z - .06), 4)
    out.append(fin(bm, "riv", "hull")); bm = bmesh.new()
    for a, b in ((-13.9, -9.9), (-9.7, -6.4), (-6.2, -1.6)):   # 날개 뒤쪽 틈
        x, y, z = at(-.40, (a + b) / 2); bxm(bm, (.012, (b - a) / 2, .012), 0, (x, y, z), 1)
        for q in (a, b): x, y, z = at(-.68, q); bxm(bm, (.44, .008, .012), 0, (x, y, z + .02), 1)
    out.append(fin(bm, "gap", "dark")); bm = bmesh.new(); gl = bmesh.new()
    for x in (-9, -7.6, -6.2, -4.8, -3.4, 3.1):
        sc, zc = sec(x)
        for y in (-1, 1): gasket(bm, (x, y * 1.32 * sc, Z0 + .70), .21, .27, .12, ((0, -.002), (0, .010), (.012, .016), (.035, .010), (.045, -.03)), y); bxm(gl, (.17, .004, .23), 0, (x, y * (1.32 * sc + .001), Z0 + .70), 1)
    for x in (-2.29, 2.29): bxm(bm, (.045, .07, 1.36), .03, (x, -1.29, Z0 - .615), 5)
    bxm(bm, (2.33, .07, .045), .03, (0, -1.29, Z0 + .70), 5); out += [fin(bm, "gk", "rubber"), fin(gl, "gl", "cock")]
    # 빈 자리 안: 갈빗대, 관, 전선
    bm = bmesh.new()
    for x in (-1.55, -.75, .0, .75, 1.55): bxm(bm, (.03, 1.2, .045), .006, (x, 0, FB + 2.535), 2)
    for y in (-1.05, 1.05): bxm(bm, (2.2, .05, .04), .006, (0, y, FB + 2.54), 2)
    rivets(bm, [((x + dx, -1.15 + .12 * i, FB + 2.49), (0, 0, -1)) for x in (-1.55, -.75, 0, .75, 1.55) for dx in (0,) for i in range(20)], .010); out.append(fin(bm, "rib", "bayin")); bm = bmesh.new()
    for y, r in ((.35, .022), (.45, .016), (-.42, .018)): sweep(bm, [V((-2.2 + .11 * i, y + .015 * math.sin(i * 1.3), FB + 2.47 + .012 * math.sin(i * .8))) for i in range(41)], r, seg=12)
    out.append(fin(bm, "pipe", "dark"))
    # 바퀴
    for x, r, ys, hw in ((-3.35, .62, (-.95, .95), .17), (4.55, .42, (-.22, .22), .11)):
        t = bmesh.new(); h = bmesh.new()
        for y in ys:
            pf = [(.52, -.86), (.60, -1.0), (.80, -1.0), (.93, -.88), (.985, -.62), (1, -.34), (.972, -.33), (.972, -.27), (1, -.26), (1, .26), (.972, .27), (.972, .33), (1, .34), (.985, .62), (.93, .88), (.80, 1.0), (.60, 1.0), (.52, .86)]; R0 = [[t.verts.new((x + r * a * math.cos(q), y + b * hw, max(r + r * a * math.sin(q), .004))) for a, b in pf] for q in [2 * math.pi * i / 72 for i in range(72)]]
            for i in range(72):
                for j in range(len(pf) - 1): t.faces.new((R0[i][j], R0[(i + 1) % 72][j], R0[(i + 1) % 72][j + 1], R0[i][j + 1]))
            cylm(h, r * .53, hw * .78, (x, y, r), "y"); cylm(h, r * .20, hw * 1.08, (x, y, r), "y")
            for i in range(8): cylm(h, .018, .03, (x + r * .36 * math.cos(i * math.pi / 4), y - hw * .78, r + r * .36 * math.sin(i * math.pi / 4)), "y", 6, 0)
        out += [fin(t, "tire", "rubber", 40), fin(h, "hub", "zinc")]; c = bmesh.new(); cylm(c, .055, .45, (x, 0, r + .65)); out.append(fin(c, "oleo", (.62, .62, .62))); c = bmesh.new(); cylm(c, .11, .95, (x, 0, r + 1.75)); cylm(c, .07, abs(ys[0]) + .02, (x, 0, r), "y"); cylm(c, .10, .11, (x, 0, r + .06))
        for s_ in (-1, 1): bxm(c, (.10, .03, .02), .006, (x - .16, 0, r + .45 + s_ * .14), 2, M.Rotation(s_ * .9, 4, "Y"))
        if x < 0: bxm(c, (.12, .85, .09), .03, (x, 0, r + .72)); bxm(c, (.45, .012, .42), .01, (x, -1.12, r + 1.55))
        out.append(fin(c, "strut", "zinc")); c = bmesh.new(); sweep(c, [V((x + .12 + .03 * math.sin(i * .5), -.03, r + .1 + .09 * i)) for i in range(20)], .012, seg=8); out.append(fin(c, "hose", "dark"))
    return out

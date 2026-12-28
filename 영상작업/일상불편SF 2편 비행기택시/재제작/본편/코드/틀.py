# -*- coding: utf-8 -*-
"""2편의 객실·기체·비행기를 입체(거리장)로 정의하고 구도 그림을 그린다. 모든 컷이 이 틀에서 나오므로 크기·개수가 같다.
단위 m, z가 위, 객실 길이 = x, 문은 -y 쪽. 장면은 장면.py에 있다."""
import torch, math, numpy as np
from PIL import Image
G = torch.device("cuda"); torch.cuda.set_per_process_memory_fraction(.16); T = lambda *a: torch.tensor(a, device=G, dtype=torch.float32)
GM = .68      # 밝기
ln = lambda v: torch.linalg.vector_norm(v, dim=-1)
class S:
    def __init__(s): s.o = []; s.disc = []; s.off = (0, 0, 0); s.bg = False
    def at(s, x=0, y=0, z=0): s.off = (x, y, z); return s
    def add(s, f, col, c=(0, 0, 0), spec=.1, m=None, sz=1., rad=1e6, kp=None):         # f는 물체 좌표에서 잰다. (c, m, sz)로 다른 순간의 같은 점을 찾는다
        s.o.append((f, col, T(*[a + b for a, b in zip(c, s.off)]), torch.eye(3, device=G) if m is None else m, spec, sz, s.bg, rad, kp))
    def box(s, c, h, col, r=.01, rz=0, ry=0, rx=0, spec=.1):
        hh = T(*h) - r
        def f(p): q = p.abs() - hh; return ln(q.clamp(min=0)) + q.amax(-1).clamp(max=0) - r
        s.add(f, col, c, spec, R(rx, ry, rz), 1., math.sqrt(sum(a * a for a in h)), ("box", (*[a - r for a in h], r)))
    def cyl(s, c, r, h, col, ax="z", b=.005, spec=.2):               # h = 절반 길이
        def f(p): q = torch.stack([ln(p[..., :2]) - r + b, p[..., 2].abs() - h + b], -1); return ln(q.clamp(min=0)) + q.amax(-1).clamp(max=0) - b
        s.add(f, col, c, spec, {"x": R(0, 90, 0), "y": R(-90, 0, 0), "z": None}[ax], h, math.hypot(r, h), ("cyl", (r, h, b, 0)))
    def cap(s, a, b, r, col, spec=.2):
        d = T(*[y - x for x, y in zip(a, b)]); L = (d * d).sum()
        def f(p): t = ((p * d).sum(-1) / L).clamp(0, 1); return ln(p - t[..., None] * d) - r
        s.add(f, col, a, spec, None, 1., float(L.sqrt()) + r, ("cap", (*d.tolist(), r)))
    def tor(s, c, R0, r, col, ax="y", arc=None, m=None, spec=.3):    # ax = 구멍 방향, arc=(가운데각, 절반각) 라디안
        def f(p):
            u, v, w = {"y": (p[..., 0], p[..., 2], p[..., 1]), "x": (p[..., 1], p[..., 2], p[..., 0]), "z": (p[..., 0], p[..., 1], p[..., 2])}[ax]
            if arc is None: return torch.hypot(torch.hypot(u, v) - R0, w) - r
            A = torch.atan2(v, u) - arc[0]; A = torch.atan2(A.sin(), A.cos()).clamp(-arc[1], arc[1]) + arc[0]
            return ln(torch.stack([u - R0 * A.cos(), v - R0 * A.sin(), w], -1)) - r
        s.add(f, col, c, spec, m, 1., R0 + r, ("tor" + ax, (R0, r, arc[0] if arc else 0, arc[1] if arc else math.pi)) if ax != "z" else None)
    def coil(s, c, R0, r, h, n, col):                                # 스프링, 가운데 c, 절반높이 h, n바퀴
        pt = 2 * h / n
        def f(p):
            th = torch.atan2(p[..., 1], p[..., 0]) / (2 * math.pi) * pt; z = p[..., 2]; k = torch.round((z - th) / pt)
            zz = (th + k * pt).clamp(-h, h); return .8 * (torch.hypot(torch.hypot(p[..., 0], p[..., 1]) - R0, z - zz) - r)
        s.add(f, col, c, .3, None, h, math.hypot(R0 + r, h), ("coil", (R0, r, h, n)))
    def fn(s, f, col, c=(0, 0, 0), spec=.1, rad=1e6): s.add(f, col, c, spec, None, 1., rad)
    def rotor(s, c, r, tilt=0): s.disc.append(([a + b for a, b in zip(c, s.off)], r))
    def plan(s, use):
        key = "all" if use is None else tuple(use); PL = s.__dict__.setdefault("PL", {})
        if key in PL: return PL[key]
        g = {}
        for i in (range(len(s.o)) if use is None else use): k = s.o[i][8]; g.setdefault(k[0] if k else i, []).append(i)
        if len(PL) > 400: PL.clear()
        PL[key] = r = [(k, torch.tensor(ix, device=G), torch.stack([s.o[i][2] for i in ix]), torch.stack([s.o[i][3] for i in ix]), T(*[s.o[i][8][1] for i in ix]) if isinstance(k, str) else None) for k, ix in g.items()]; return r
    def d(s, p, want=False, use=None):
        """같은 종류의 물체는 한꺼번에 잰다"""
        N = len(p); best = torch.full((N,), 1e9, device=G); idx = torch.zeros(N, dtype=torch.long, device=G)
        for a in range(0, max(N, 1), 50000):
            P = p[a:a + 50000]; B = best[a:a + 50000]; J = idx[a:a + 50000]
            for k, ix, C, M, A in s.plan(use):
                q = torch.einsum("nkj,kji->nki", P[:, None] - C, M) if len(ix) else None; x, y, z = q.unbind(-1)
                if k == "box": w = q.abs() - A[:, :3]; v = ln(w.clamp(min=0)) + w.amax(-1).clamp(max=0) - A[:, 3]
                elif k == "cyl": w = torch.stack([torch.hypot(x, y) - A[:, 0] + A[:, 2], z.abs() - A[:, 1] + A[:, 2]], -1); v = ln(w.clamp(min=0)) + w.amax(-1).clamp(max=0) - A[:, 2]
                elif k == "cap": t = ((q * A[:, :3]).sum(-1) / (A[:, :3] ** 2).sum(-1)).clamp(0, 1); v = ln(q - t[..., None] * A[:, :3]) - A[:, 3]
                elif k in ("torx", "tory"):
                    u, vv, w = (x, z, y) if k == "tory" else (y, z, x); th = torch.atan2(vv, u) - A[:, 2]; th = torch.minimum(torch.maximum(torch.atan2(th.sin(), th.cos()), -A[:, 3]), A[:, 3]) + A[:, 2]
                    v = torch.sqrt((u - A[:, 0] * th.cos()) ** 2 + (vv - A[:, 0] * th.sin()) ** 2 + w * w) - A[:, 1]
                elif k == "coil":
                    pt = 2 * A[:, 2] / A[:, 3]; th = torch.atan2(y, x) / (2 * math.pi) * pt; kk = torch.round((z - th) / pt); zz = torch.minimum(torch.maximum(th + kk * pt, -A[:, 2]), A[:, 2]); v = .8 * (torch.hypot(torch.hypot(x, y) - A[:, 0], z - zz) - A[:, 1])
                else: v = s.o[k][0](q[:, 0])[:, None]
                v, w = v.min(-1)
                if want: J[:] = torch.where(v < B, ix[w], J)
                B[:] = torch.minimum(B, v)
        return (best, idx) if want else best
    def pack(s): s.C = torch.stack([o[2] for o in s.o]); s.RD = T(*[o[7] for o in s.o])
    def near_line(s, a, u, r0, k=0, back=0):                         # a에서 u로 가는 굵은 선(반지름 r0 + k*거리)에 닿는 물체
        q = s.C - a; t = (q @ u).clamp(min=-1e9); w = ln(q - t[:, None].clamp(min=0) * u); return ((w < s.RD * 1.02 + r0 + k * t.clamp(min=0) + .02)).nonzero()[:, 0].tolist()
def R(rx, ry, rz):
    a, b, c = [math.radians(v) for v in (rx, ry, rz)]
    X = T((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))); Y = T((math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b)))
    Z = T((math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1)); return Z @ Y @ X
@torch.no_grad()
def render(s, out, eye, look, hfov=45, w=864, h=1536, sky=((.80, .82, .84), (.66, .70, .75)), far=130, ss=1, sun=(-.4, -.5, .8), haze=.004, ortho=0, raw=False):
    """raw=True면 그림 대신 화소마다 (색, 물체 번호, 물체 좌표, 거리)를 준다"""
    e, l = T(*eye), T(*look); f = l - e; f = f / f.norm(); r = torch.linalg.cross(f, T(0, 0, 1)); r = r / r.norm(); u = torch.linalg.cross(r, f); s.pack()
    W, H = int(w * ss), int(h * ss); k = math.tan(math.radians(hfov / 2)); im = torch.zeros(H, W, 3, device=G); L = T(*sun); L = L / L.norm()
    ID = torch.full((H, W), -1, device=G); QQ = torch.zeros(H, W, 3, device=G); DD = torch.full((H, W), 1e9, device=G); AL = torch.zeros(H, W, device=G); tw, th = 288, 256
    for y0 in range(0, H, th):
      for x0 in range(0, W, tw):
        sl = (slice(y0, min(H, y0 + th)), slice(x0, min(W, x0 + tw)))
        ys = (torch.arange(y0, sl[0].stop, device=G) + .5) / H * 2 - 1; xs = (torch.arange(x0, sl[1].stop, device=G) + .5) / W * 2 - 1; Y, X = torch.meshgrid(ys, xs, indexing="ij"); sh2 = Y.shape
        D = f + X[..., None] * k * r - Y[..., None] * k * H / W * u; D = (D / ln(D)[..., None]).reshape(-1, 3); E0 = e.expand(len(D), 3); use = None
        if ortho: E0 = (e + X[..., None] * ortho / 2 * r - Y[..., None] * ortho / 2 * H / W * u).reshape(-1, 3); D = f.expand(len(D), 3)
        else: mid = D.mean(0); mid = mid / mid.norm(); cs = float((D @ mid).min()); use = s.near_line(e, mid, 0, math.sqrt(1 - cs * cs) / cs + .01)
        t = torch.full((len(D),), .02, device=G); act = torch.arange(len(D), device=G)
        for it in range(200):
            v = s.d(E0[act] + D[act] * t[act, None], use=use) if use is None or use else torch.full((len(act),), 1e9, device=G); t[act] += v * .95; act = act[(v > .0004 * (1 + t[act] * .5)) & (t[act] < far)]
            if len(act) < (60 if it > 90 else 1): break
        hit = t < far; c = torch.empty(len(D), 3, device=G); z = D[:, 2].clamp(0, 1)[:, None] ** .6; c[:] = T(*sky[0]) * (1 - z) + T(*sky[1]) * z
        ix = hit.nonzero()[:, 0]; idd = torch.full((len(D),), -1, device=G); qq = torch.zeros(len(D), 3, device=G)
        if len(ix):
            p = E0[ix] + D[ix] * t[ix, None]; eps = (.0006 * (1 + t[ix] * .3))[:, None]; n = torch.zeros_like(p)
            for q in (T(1, -1, -1), T(-1, -1, 1), T(-1, 1, -1), T(1, 1, 1)): n += q * s.d(p + q * eps, use=use)[:, None]
            n = n / ln(n)[:, None].clamp(min=1e-9); _, m = s.d(p, True, use); al = torch.zeros_like(p); sp = torch.zeros(len(p), device=G); idd[ix] = m
            for i in m.unique().tolist():
                _, col, oc, om, spc = s.o[i][:5]; q = m == i; lc = (p[q] - oc) @ om; qq[ix[q]] = lc
                al[q] = col(lc, n[q]) if callable(col) else T(*col); sp[q] = spc
            pm = p.mean(0); rr0 = float(ln(p - pm).max()); u1 = ((ln(s.C - pm) < s.RD + rr0 + 1.6)).nonzero()[:, 0].tolist(); u2 = s.near_line(pm, L, rr0 + .3, .25)
            ao = torch.zeros(len(p), device=G)
            for a, wt in ((.03, .5), (.09, .4), (.25, .35), (.6, .3), (1.4, .25)): ao += wt * (a - s.d(p + n * a, use=u1)).clamp(min=0) / a
            ao = (1 - ao * .62).clamp(.06, 1); sh = torch.ones(len(p), device=G); tt = torch.full((len(p),), .03, device=G)
            for _ in range(30): v = s.d(p + n * .01 + L * tt[:, None], use=u2); sh = torch.minimum(sh, 3 * v / tt); tt += v.clamp(.02, .8)
            sh = sh.clamp(0, 1); dif = (n * L).sum(-1).clamp(min=0) * sh; amb = .55 + .45 * n[:, 2]; rf = D[ix] - 2 * (D[ix] * n).sum(-1, keepdim=True) * n
            q = al * (.78 * amb * ao + .42 * dif)[:, None] + (sp * (rf[:, 2].clamp(0, 1) * .8 + .1) * ao)[:, None]
            g = torch.exp(-t[ix] * haze)[:, None]; c[ix] = q * g + T(*sky[0]) * (1 - g)
        A = torch.zeros(len(D), device=G)
        for cc, rr in ([] if ortho else s.disc):                      # 빠르게 도는 날개 = 흐린 원판
            cc = T(*cc); tq = (cc[2] - e[2]) / D[:, 2]; p = e + D * tq[:, None]; rho = ln((p - cc)[:, :2]) / rr; ok = (tq > 0) & (rho < 1) & (tq < t); a = torch.where(ok, (.16 + .20 * rho) * ((1 - rho) * 40).clamp(0, 1), 0.); A = 1 - (1 - A) * (1 - a)
        if not raw: c = c * (1 - A[:, None]) + T(.17, .18, .19) * A[:, None]
        im[sl] = c.reshape(*sh2, 3); ID[sl] = idd.reshape(sh2); QQ[sl] = qq.reshape(*sh2, 3); DD[sl] = torch.where(hit, t, 1e9).reshape(sh2); AL[sl] = A.reshape(sh2)
    if raw: return im.clamp(0, 1) ** GM, ID, QQ, DD, AL
    im = torch.nn.functional.interpolate(im.permute(2, 0, 1)[None], (h, w), mode="area")[0].permute(1, 2, 0).clamp(0, 1) ** GM
    a = (im.cpu().numpy() * 255 + .5).astype(np.uint8); Image.fromarray(a).save(out); return a

# -*- coding: utf-8 -*-
"""실사 그림의 재질을 입체 틀에 붙여, 틀이 움직이는 대로 정확히 옮긴다(납작한 층이 아니라 화소마다 입체 위치로 찾는다).
Mover(카메라, [(그림, 그 그림의 자세 장면), ...], 빈배경 그림).frame(자세 장면) -> 720x1280 그림"""
from 장면 import *
import torch.nn.functional as NF
CR = []          # 비어 있지 않으면 이 네모들(0..1의 x0,y0,x1,y1) 안만 자세히 계산한다
def rd(f, W, H): return torch.nn.functional.interpolate(torch.tensor(np.array(Image.open(os.path.join(os.path.dirname(O), f)).convert("RGB")), device=G).float().permute(2, 0, 1)[None] / 255, (H, W), mode="bicubic", antialias=True).clamp(0, 1)
def basis(c):
    e, l = T(*c["eye"]), T(*c["look"]); f = l - e; f = f / f.norm(); r = torch.linalg.cross(f, T(0, 0, 1)); r = r / r.norm(); return e, f, r, torch.linalg.cross(r, f), math.tan(math.radians(c["hfov"] / 2))
@torch.no_grad()
def trace(s, c, W, H, bg, far=130, coarse=False):
    """물체 번호·물체 좌표·거리만 빠르게. bg=True 배경만, False 움직이는 것만, None 모두"""
    e, f, r, u, k = basis(c); s.pack(); sel = {i for i, o in enumerate(s.o) if bg is None or o[6] == bg}
    ID = torch.full((H, W), -1, device=G); Q = torch.zeros(H, W, 3, device=G); D0 = torch.full((H, W), 1e9, device=G); near = None
    if not coarse and W > 700:                                       # 4분의 1 크기로 먼저 찾고, 물체가 있는 곳만 자세히
        dc = trace(s, c, W // 4, H // 4, bg, far, True)[2][None, None]; dc = -NF.max_pool2d(-dc, 5, 1, 2); near = NF.interpolate(dc, (H, W), mode="nearest")[0, 0]
    th_ = .0035 if coarse else .0002
    TL = [(y, min(H, y + 480), x, min(W, x + 540)) for y in range(0, H, 480) for x in range(0, W, 540)] if coarse or not CR else [(int(b[1] * H), int(b[3] * H), int(b[0] * W), int(b[2] * W)) for b in CR]
    for y0, y1, x0, x1 in TL:
        ys = (torch.arange(y0, y1, device=G) + .5) / H * 2 - 1; xs = (torch.arange(x0, x1, device=G) + .5) / W * 2 - 1; Y, X = torch.meshgrid(ys, xs, indexing="ij")
        D = f + X[..., None] * k * r - Y[..., None] * k * H / W * u; D = (D / ln(D)[..., None]).reshape(-1, 3); mid = D.mean(0); mid = mid / mid.norm(); cs = float((D @ mid).min())
        use = [i for i in s.near_line(e, mid, 0, math.sqrt(1 - cs * cs) / cs + .01) if i in sel]
        if not use: continue
        t = torch.full((len(D),), .02, device=G); act = torch.arange(len(D), device=G)
        if near is not None:
            n0 = near[y0:y1, x0:x1].reshape(-1); t = torch.where(n0 < far, (n0 * .985 - .06).clamp(min=.02), 1e9); act = (n0 < far).nonzero()[:, 0]
            if len(act) == 0: continue
        for it in range(60 if near is not None else 160):
            v = s.d(e + D[act] * t[act, None], use=use); t[act] += v * .95; act = act[(v > .0002 + th_ * t[act]) & (t[act] < far)]
            if len(act) < (60 if it > 40 else 1): break
        if near is not None: t[act] = torch.where(s.d(e + D[act] * t[act, None], use=use) > .0006 * t[act] + .0004, 1e9, t[act]) if len(act) else t[act]
        ix = (t < far).nonzero()[:, 0]
        if len(ix) == 0: continue
        p = e + D[ix] * t[ix, None]; m = s.d(p, True, use)[1]; q = torch.zeros_like(p)
        for i in m.unique().tolist(): j = m == i; q[j] = (p[j] - s.o[i][2]) @ s.o[i][3]
        sh = Y.shape; a = torch.full((len(D),), -1, device=G); a[ix] = m; b = torch.zeros(len(D), 3, device=G); b[ix] = q; ys0 = slice(y0, y0 + sh[0]); xs0 = slice(x0, x0 + sh[1])
        ID[ys0, xs0] = a.reshape(sh); Q[ys0, xs0] = b.reshape(*sh, 3); D0[ys0, xs0] = torch.where(t < far, t, 1e9).reshape(sh)
    return ID, Q, D0
def clean(I, ID, D, r=4):
    """물체 가장자리에 묻은 배경색을 같은 물체의 안쪽 색으로 바꾼다"""
    d = D.clamp(max=200)[None, None]; mx = NF.max_pool2d(d, 2 * r + 1, 1, r); mn = -NF.max_pool2d(-d, 2 * r + 1, 1, r); ed = ((mx - mn) > .06 * mn + .03)[0, 0]; O2 = I.clone()
    for i in ID[ed].unique().tolist():
        if i < 0: continue
        m = ID == i; ys, xs = m.nonzero(as_tuple=True); a, b, c, e = max(int(ys.min()) - 12, 0), int(ys.max()) + 13, max(int(xs.min()) - 12, 0), int(xs.max()) + 13; mm = m[a:b, c:e]; g = (mm & ~ed[a:b, c:e]).float()[None, None]
        if g.sum() < 50: continue
        k = 21; n = NF.avg_pool2d(g, k, 1, k // 2, count_include_pad=True); q = NF.avg_pool2d(I[:, :, a:b, c:e] * g, k, 1, k // 2) / n.clamp(min=1e-6); w = (mm & ed[a:b, c:e] & (n[0, 0] > .01)); O2[0][:, a:b, c:e][:, w] = q[0][:, w]
    return O2
class Mover:
    def __init__(s, cam, layers, plate, W=1080, H=1920, shadow=True):
        s.c, s.W, s.H, s.sh = cam, W, H, shadow; s.L = []; s.P = rd(plate, W, H)
        for im, sc in layers:
            I = rd(im, W, H); ID, Q, D = trace(sc, cam, W, H, None); I = clean(I, ID, D); s.L.append((I, sc, ID, D))
        I, sc, ID, D = s.L[0]; s.bgD = trace(sc, cam, W, H, True)[2]; s.mean = {}
        for i in range(len(sc.o)):
            m = ID == i
            if m.sum() > 30: s.mean[i] = I[0][:, m].median(1).values
        s.l0 = s.light(sc, True) if shadow else None
    def light(s, sc, only=False):                                    # 바닥·배경에 드리우는 그림자 (작게 그려 비율만 쓴다)
        q = sc
        if only: q = S(); q.o = [o for o in sc.o if o[6]]
        c, ID = render(q, None, w=216, h=384, raw=True, **s.c)[:2]; bg = torch.tensor([bool(o[6]) for o in q.o] + [False], device=G); return c.mean(-1), bg[ID], ID < 0
    def shade(s, sc):                                                # 하늘은 그대로, 물체가 가린 자리는 둘레 값으로 메워 윤곽이 번지지 않게
        c, g, k = s.light(sc); c0, g0, _ = s.l0; m = (g & g0).float(); m = -NF.max_pool2d(-m[None, None], 3, 1, 1); r = (c / c0.clamp(min=.02)).clamp(.1, 1.1)[None, None]; r = torch.where(torch.isfinite(r), r, 1.); out = torch.ones_like(r); w = m.clone(); v = r * m
        for z in (3, 7, 15, 31):
            a = NF.avg_pool2d(r * m, z, 1, z // 2, count_include_pad=False); n = NF.avg_pool2d(m, z, 1, z // 2, count_include_pad=False); h = (w <= 0) & (n > .02); v = torch.where(h, a / n.clamp(min=1e-3), v); w = torch.where(h, 1., w)
        sky = s.l0[2][None, None]; return torch.where((w > 0) & ~sky, v, out)[0, 0]
    @torch.no_grad()
    def frame(s, sc, wt=None, ratio=None, disc=True):
        """wt = 층마다의 세기(여러 장을 섞을 때)"""
        e, f, r, u, k = basis(s.c); W, H = s.W, s.H; ID, Q, D = trace(sc, s.c, W, H, False); vis = (ID >= 0) & (D < s.bgD + .02); s.lastID = torch.where(vis, ID, -1); out = s.P[0].permute(1, 2, 0).clone()
        if ratio is not None: out = out * NF.interpolate(ratio[None, None], (H, W), mode="bicubic")[0, 0, ..., None].clamp(.15, 1.15)
        ids, q, d = ID[vis], Q[vis], D[vis]; col = torch.zeros(len(q), 3, device=G); w = torch.zeros(len(q), device=G)
        for n, (I, s0, ID0, D0) in enumerate(s.L):
            p = torch.zeros_like(q)
            for i in ids.unique().tolist():
                j = ids == i; qq = q[j].clone(); qq[:, 2] *= s0.o[i][5] / sc.o[i][5]; p[j] = qq @ s0.o[i][3].T + s0.o[i][2]
            v = p - e; z = v @ f; x = (v @ r) / z / k; y = -(v @ u) / z / k * W / H; g = torch.stack([x, y], -1)[None, None]; dd = ln(v)
            smp = NF.grid_sample(I, g, mode="bicubic", align_corners=False)[0, :, 0].T; near = NF.grid_sample(D0[None, None], g, mode="nearest", align_corners=False)[0, 0, 0]
            idn = NF.grid_sample(ID0[None, None].float(), g, mode="nearest", align_corners=False)[0, 0, 0].long()
            ok = ((near - dd).abs() < .02 + .004 * dd) & (idn == ids) & (x.abs() < .998) & (y.abs() < .998); a = ok.float() * (1. if wt is None else wt[n]) * (1. if n == 0 or wt is not None else (w <= 0).float()); col += smp * a[:, None]; w += a; f0 = a > 0 if n == 0 else f0
        mm = torch.stack([s.mean.get(i, T(.3, .3, .3)) for i in range(len(sc.o))])[ids]; col = torch.where((w > 1e-4)[:, None], col / w.clamp(min=1e-4)[:, None], mm); 
        rz = min([float(o[2][2]) for o in sc.o if o[8] and o[8][0] == 'tory'] + [1e9])
        for i in ids.unique().tolist():                                          # 도는 갈고리는 자세마다 보이는 면이 달라 사진 재질이 조각난다 -> 쇠 재질을 직접 칠한다
            o = sc.o[i]
            hk = bool(o[8] and o[8][0] in ("torx", "tory")); ring = hk and o[8][1][3] >= 3   # 고리도 통째로 칠해 조각이 지지 않게
            if not hk and (o[6] or o[7] > .35): continue
            j = ids == i; m4 = s.mean.get(i, T(.3, .3, .3)); tm = getattr(s, 'tame', False) and rz - .05 < float(o[2][2]) < rz + 1.45 and not callable(o[1])
            if tm and not hk: m4 = T(*o[1]).clamp(min=.12) ** .68 * .62
            elif not hk: j = j & (~f0)   # 첫 그림에서 가려졌던 작은 쇠붙이가 뒤 배경색을 잘못 집은 화소
            if not bool(j.any()): continue
            ql = q[j]; n = torch.zeros_like(ql)
            for t4 in (T(1, -1, -1), T(-1, -1, 1), T(-1, 1, -1), T(1, 1, 1)): n += t4 * o[0](ql + t4 * .0008)[:, None]
            n = (n / ln(n)[:, None].clamp(min=1e-9)) @ o[3].T; pw = ql @ o[3].T + o[2]; vw = e - pw; vw = vw / ln(vw)[:, None]; L = T(-.4, -.5, .8); L = L / ln(L); hv = L + vw; hv = hv / ln(hv)[:, None]
            near = [a for a in range(len(sc.o)) if a != i and float(ln(sc.o[a][2] - o[2])) < sc.o[a][7] + .5]; ao = 1.
            for a4 in (.02, .06): ao = ao * (.45 + .55 * (sc.d(pw + n * a4, use=near) / a4).clamp(0, 1))
            g4 = .80 + .28 * noi(ql, 45, 3) + .16 * (noi(ql * T(1., 1., 1.), 160, 2) - .5); v4 = (.15 + .13 * (.5 + .5 * n[:, 2]) + .20 * (n @ L).clamp(min=0)) * g4 * ao + .16 * (n * hv).sum(-1).clamp(min=0) ** 22 * ao
            ru = ((noi(ql, 24, 3) - .60) * 6).clamp(0, 1)[:, None] * .55; v4 = v4 * (1.45 if ring else 1.); ru = torch.maximum(ru, ((-ql[:, 2] / o[8][1][0] - .35 + (noi(ql, 30, 3) - .5) * 1.6) * 1.8).clamp(0, 1)[:, None] * .75) if ring else ru; c4 = v4[:, None] * T(1., 1., 1.02); col[j] = c4 * (1 - ru) + v4[:, None] * T(1.15, .72, .45) * ru if hk else (v4 / .34)[:, None] * m4
        out[vis] = col.clamp(0, 1); s.miss = float((w <= 1e-4).float().mean()) if len(w) else 0
        if disc and sc.disc:
            ys = (torch.arange(H, device=G) + .5) / H * 2 - 1; xs = (torch.arange(W, device=G) + .5) / W * 2 - 1; Y, X = torch.meshgrid(ys, xs, indexing="ij"); V = f + X[..., None] * k * r - Y[..., None] * k * H / W * u; V = V / ln(V)[..., None]; dn = torch.where(vis, D, s.bgD)
            for n, (cc, rr) in enumerate(sc.disc):
                cc = T(*cc); t = (cc[2] - e[2]) / V[..., 2]; p = e + V * t[..., None] - cc; rho = ln(p[..., :2]) / rr; th = torch.atan2(p[..., 1], p[..., 0]); ph = getattr(sc, "t", 0) * 2.13 + n * 1.7
                a = (.13 + .13 * (1 - rho) ** 2 + .05 * torch.cos(2 * (th - ph)) ** 6 + .015 * torch.sin(rho * 40)) * ((1 - rho) * 18).clamp(0, 1) * (rho > .07); a = torch.where((t > 0) & (rho < 1) & (t < dn), a, 0.)[..., None]; out = out * (1 - a) + T(.22, .23, .24) * a
        return NF.interpolate(out.permute(2, 0, 1)[None], (1280, 720), mode="area")[0]
def save(t, f): Image.fromarray((t.permute(1, 2, 0).clamp(0, 1).cpu().numpy() * 255 + .5).astype(np.uint8)).save(os.path.join(os.path.dirname(O), f))

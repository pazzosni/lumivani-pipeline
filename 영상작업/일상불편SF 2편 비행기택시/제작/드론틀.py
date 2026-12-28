# -*- coding: utf-8 -*-
"""드론의 입체 틀 그리기(토치 광선 추적). 단위 m. 결과 재료\\드론틀.png(초록 배경), 드론틀_앞.png(앞쪽 부품 가림막)
틀: 안쪽 4.7x2.4 빈 직사각형, 네 귀퉁이에 덕트 날개. 카메라는 14m 앞, 2.9m 아래."""
import torch, numpy as np, os, sys
from PIL import Image
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "재료"); dv = "cuda"; W, H = 1344, 768; SS = 2; PX = 150.   # 1m = 150px (z=0 평면)
CX, CZ, RAD, HT = 3.02, 1.62, .78, .40
V = lambda *a: torch.tensor(a, device=dv, dtype=torch.float32)
def box(p, c, b, r=.03): q = (p-V(*c)).abs()-V(*b)+r; return q.clamp(min=0).norm(dim=-1)+q.max(-1).values.clamp(max=0)-r
def ring(p, c):
    d = p-V(*c); l = d[..., [0, 2]].norm(dim=-1); q = torch.stack([(l-RAD).abs()-.055, d[..., 1].abs()-HT/2], -1)+.04; return q.clamp(min=0).norm(dim=-1)+q.max(-1).values.clamp(max=0)-.04
def hub(p, c): d = p-V(*c); l = d[..., [0, 2]].norm(dim=-1); q = torch.stack([l-.15, d[..., 1].abs()-.15], -1)+.05; return q.clamp(min=0).norm(dim=-1)+q.max(-1).values.clamp(max=0)-.05
def disc(p, c): d = p-V(*c); l = d[..., [0, 2]].norm(dim=-1); return torch.maximum(l-RAD+.03, d[..., 1].abs()-.012)
def scene(p):
    o = []
    for z in (-1.32, 1.32): o.append((box(p, (0, 0, z), (2.62, .13, .11)), 0))
    for x in (-2.48, 2.48): o.append((box(p, (x, 0, 0), (.12, .11, 1.32)), 0))
    for x in (-1.45, 1.45):
        for z in (-1.32, 1.32): o.append((box(p, (x, -.10, z), (.17, .17, .15)), 1))      # 걸쇠 집게
    for x in (-CX, CX):
        for z in (-CZ, CZ):
            c = (x, .06, z); o += [(ring(p, c), 2), (hub(p, c), 1), (disc(p, (x, .10, z)), 3)]
            o.append((box(p, (x, -.05, z), (RAD, .025, .035), .01), 1)); o.append((box(p, (x, -.05, z), (.035, .025, RAD), .01), 1))
    for z in (-1.32, 1.32): o.append((box(p, (0, .02, z*1.09), (.55, .02, .02), .005), 4))
    d = torch.stack([a for a, _ in o], -1); m, i = d.min(-1); return m, torch.tensor([k for _, k in o], device=dv)[i]
cam = V(0, -2.9, -14.); f = 14.*PX*SS
y, x = torch.meshgrid(torch.arange(H*SS, device=dv), torch.arange(W*SS, device=dv), indexing="ij"); X, Y = (x+.5-W*SS/2)/f, -(y+.5-H*SS/2)/f
d = torch.stack([X, Y+2.9/14., torch.ones_like(X)], -1); d = d/d.norm(dim=-1, keepdim=True)      # 화면을 세운 채 위로 옮긴 렌즈(세로선이 안 기운다)
with torch.no_grad():
    t = torch.full_like(X, 10.); 
    for _ in range(110): m, i = scene(cam+d*t[..., None]); t = (t+m).clamp(max=30)
    p = cam+d*t[..., None]; hit = m < .01; e = .004; g = torch.stack([scene(p+V(*u))[0]-scene(p-V(*u))[0] for u in ((e, 0, 0), (0, e, 0), (0, 0, e))], -1); n = g/g.norm(dim=-1, keepdim=True).clamp(min=1e-6)
    ao = sum(((k*.09-scene(p+n*k*.09)[0])/2**k).clamp(min=0) for k in range(1, 5)); ao = (1-2.2*ao).clamp(.25, 1)
    L = V(-.45, .75, -.5); L = L/L.norm(); s = torch.full_like(t, .05); sh = torch.ones_like(t)
    for _ in range(40): q = scene(p+n*.02+L*s[..., None])[0]; sh = torch.minimum(sh, (10*q/s).clamp(0, 1)); s = s+q.clamp(.02, .3)
    base = torch.tensor([[62, 65, 70], [40, 42, 46], [52, 55, 60], [58, 60, 64], [255, 140, 40]], device=dv, dtype=torch.float32)[i]
    dif = (n@L).clamp(min=0)*sh; amb = .55+.35*n[..., 1]; h = L-d; h = h/h.norm(dim=-1, keepdim=True); sp = (n*h).sum(-1).clamp(min=0)**40*sh; rim = (1+(n*d).sum(-1)).clamp(0, 1)**3
    c = base*(amb*ao+1.15*dif)[..., None]+(95*sp+45*rim*ao)[..., None]; c[i == 4] = base[i == 4]
    P = c.clamp(0, 255)*hit[..., None]+V(60, 200, 80)*(~hit)[..., None]; fr = (hit & (p[..., 2] < 0)).float()
    dn = lambda a: torch.nn.functional.avg_pool2d(a.permute(2, 0, 1)[None], SS)[0].permute(1, 2, 0).cpu().numpy()
    Image.fromarray(dn(P).round().astype("uint8")).save(os.path.join(R, "드론틀.png")); Image.fromarray((dn(fr[..., None])[..., 0]*255).round().astype("uint8")).save(os.path.join(R, "드론틀_앞.png")); Image.fromarray((dn(hit.float()[..., None])[..., 0]*255).round().astype("uint8")).save(os.path.join(R, "드론틀_전체.png"))

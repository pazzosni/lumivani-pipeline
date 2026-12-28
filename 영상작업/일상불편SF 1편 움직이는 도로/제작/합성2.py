# -*- coding: utf-8 -*-
"""v2 합성 (그래픽카드 안 씀). python 합성2.py c2|c4 [프레임,.. 미리보기]  결과 영상\\c2_합성v2.mp4, c4_합성v2.mp4
같은 거리·같은 카메라·같은 차 그림(재료\\v2\\차.npz, 차준비.py). c2 는 차마다 섰다 갔다, c4 는 길 이음새와 차가 v*t 로 정확히 함께 간다."""
import sys, os, subprocess, functools, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, zoom
from scipy.spatial import Delaunay
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import 합성 as A, 차준비 as B
K = 1920/1344; W, HH, FPS = 1080, 1920, 30; M = os.path.join(A.R, "재료", "v2"); LEN = {"c2": 3.0, "c4": 4.6}
V = A.View(402, 97, 8.27, 1700, .0277); LX = [-7., -3.5, 0., 3.5, 7.]; F, HC, HF = V.F, V.Hc, B.HF
HAZE = np.array((205, 178, 158), np.float32)
C = None
def load():
    """차 그림과 축소본"""
    global C
    if C is not None: return C
    d = np.load(os.path.join(M, "차.npz")); C = {}
    for k in B.SRC:
        im = d[k+"|im"].astype(np.float32); uv = d[k+"|uv"]; kind = B.SRC[k][1]; w, L = B.P[kind][1:]; q = B.pts(kind, L); n = len(q)//2; box = kind in ("truck", "bus")
        e = [4+i for i in range(n-4) if box or B.P[kind][0][i][0] < .7 or B.P[kind][0][i][1] > 2]; keep = [0]+e+[n]+([n+1, n+2] if k[0] == "L" else [])+([n+i for i in range(4, n)] if k[0] == "L" else [n+i for i in e])
        mip = [im]
        while mip[-1].shape[0] > 16: x = mip[-1]; mip.append((x[::2, ::2]+x[1::2, ::2]+x[::2, 1::2]+x[1::2, 1::2])/4)
        C[k] = mip, q[keep], uv[keep], w, L
    return C
def warp(p, q, P, sg=1):
    """목표점 p → 원본점 q 를 세모 조각마다 곧게 잇는다(직선이 휘지 않는다). 바깥 테두리는 전체 평균 변환으로 늘인다. P 의 원본 좌표를 돌려준다"""
    a = np.c_[p, np.ones(len(p))]; T = np.linalg.lstsq(a, q, rcond=None)[0]; lo, hi = p.min(0), p.max(0); m = (hi-lo)*.55+.05; lo, hi = lo-m, hi+m; c = (lo+hi)/2
    g = np.array([(x, y) for x in (lo[0], c[0], hi[0]) for y in (lo[1], c[1], hi[1]) if (x, y) != tuple(c)]); gq = np.c_[g, np.ones(8)]@T
    near = ((g[:, None]-p[None])**2).sum(-1).argmin(1); gq = gq+.7*(q-a@T)[near]; pp, qq = np.r_[p, g], np.r_[q, gq]
    for _ in range(6):      # 뒤집힌 조각이 있으면 가려진 점이므로 뺀다
        d = Delaunay(pp); t = d.simplices; e = lambda v: (v[t[:, 1], 0]-v[t[:, 0], 0])*(v[t[:, 2], 1]-v[t[:, 0], 1])-(v[t[:, 1], 1]-v[t[:, 0], 1])*(v[t[:, 2], 0]-v[t[:, 0], 0]); bad = (e(pp)*e(qq)*sg < 0) & (np.abs(e(qq)) > 150)
        if not bad.any(): break
        n = np.bincount(t[bad].ravel(), minlength=len(pp)); n[-8:] = 0
        if n.max() == 0: break
        k = n.argmax(); pp, qq = np.delete(pp, k, 0), np.delete(qq, k, 0); d = Delaunay(pp)
    f = P.reshape(-1, 2); k = np.maximum(d.find_simplex(f), 0); T = d.transform[k]; b = np.einsum("nij,nj->ni", T[:, :2], f-T[:, 2]); b = np.c_[b, 1-b.sum(1)]; return np.einsum("ni,nij->nj", b, qq[d.simplices[k]]).reshape(P.shape)
def bil(im, x, y):
    h, w = im.shape[:2]; x = np.clip(x-.5, 0, w-1.001); y = np.clip(y-.5, 0, h-1.001); i, j = x.astype(int), y.astype(int); a, b = (x-i)[..., None].astype(np.float32), (y-j)[..., None].astype(np.float32); f = im.reshape(-1, im.shape[2]); o = j*w+i
    return (f[o]*(1-a)+f[o+1]*a)*(1-b)+(f[o+w]*(1-a)+f[o+w+1]*a)*b
def draw(f, lb, k, flip, X, z, lamp, green, far):
    """차 한 대. f 화면, lb 켜진 등만 모으는 층"""
    mip, q, uv, w, L = load()[k]; q = q.copy(); q[:, 0] *= -1 if flip else 1; zz = z+q[:, 1]
    if z+L < 5: return
    zc = 13. if abs(X) > 1 else 11.4      # 화면 아래로 뒤가 잘린 가까운 차: 앞 끝은 제자리에 두고 안 보이는 뒤쪽만 줄여 그림이 억지로 늘어나지 않게
    if z < zc: ze = (z+L)/(1+L/zc); q[:, 1] *= ze/zc; zz = ze+q[:, 1]
    s = F/zz; p = np.stack([V.vx+V.kx*HC*s+s*(X+q[:, 0]), V.vy+s*(HC-q[:, 2]*HF)], 1)*K; c = p.mean(0); sc = np.ptp(p[:, 0])+1e-6
    x0, y0 = p.min(0)-sc*.22-1; x1, y1 = p.max(0)+(sc*.22+1, sc*.10+1); x0, y0 = max(0, int(x0)), max(0, int(y0)); x1, y1 = min(W, int(x1)+1), min(HH, int(y1)+1)
    if x1-x0 < 1 or y1-y0 < 1: return
    st = max(1, min(12, int(sc/45))); gx, gy = np.arange(x0, x1+st, st)+.5, np.arange(y0, y1+st, st)+.5; P = np.stack(np.meshgrid((gx-c[0])/sc, (gy-c[1])/sc), -1)
    m = warp((p-c)/sc, uv, P, -1 if flip else 1)
    if st > 1: yy, xx = np.mgrid[0:y1-y0, 0:x1-x0]/st; m = bil(m, xx+.5, yy+.5)
    m = m[:y1-y0, :x1-x0]; r = np.ptp(uv[:, 0])/sc; lv = np.clip(np.log2(max(r, 1))+.12+min(.45, z/260), 0, len(mip)-1.001); i = int(lv); a = lv-i; u, v = m[..., 0], m[..., 1]
    ok = ((u > 1) & (u < 1023) & (v > 1) & (v < 1023))[..., None]; t = (bil(mip[i], u/2**i, v/2**i)*(1-a)+bil(mip[i+1], u/2**(i+1), v/2**(i+1))*a)*ok
    al = t[..., 3:4]/255; hz = float(1-np.exp(-(z/far)**1.5)); c = t[..., :3]*.90; lp = t[..., 4:5]/255; gw = t[..., 5:6]/255
    if green: lum = c.mean(-1, keepdims=True); c = c+gw*np.array((6, 74, 34), np.float32)*(.55+lum/255*.9)*.36
    if lamp > 0: c = c*(1-lp*min(1, lamp))+lp*lamp*np.array((255, 62, 40), np.float32)
    c = c*(1-hz)+HAZE*hz*al; f[y0:y1, x0:x1] *= 1-al; f[y0:y1, x0:x1, :3] += c
    if lb is not None: lb[y0:y1, x0:x1] = lb[y0:y1, x0:x1]*(1-al[..., 0])+lp[..., 0]*max(0, lamp)*(1-hz*.6)
def shadow(f, k, X, z, far):
    w, L = load()[k][3:]; hz = float(np.exp(-z/far)); s = F/max(z, 5.)*K; h = w/2; T = lambda a, b, e=0: V.p(X+a, max(3., z+b))
    A.shade(f, [T(-h*1.02, -1.9), T(h*1.02, -1.9), T(h*1.08, L*.9), T(-h*1.08, L*.9)], .30*s, .42*hz)      # 해를 마주 봐서 그림자가 카메라 쪽으로
    A.shade(f, [T(-h*.98, -.55), T(h*.98, -.55), T(h*1.02, L*.95), T(-h*1.02, L*.95)], .10*s, .50*hz)
    A.shade(f, [T(-h*.94, -.06), T(h*.94, -.06), T(h*.96, .7), T(-h*.96, .7)], .035*s, .62*hz)            # 바퀴 닿는 곳
SIDE = ["L_"+x for x in "whatch bsedan gsuv sedan van blue wsuv gsedan kei bsuv truck red bus".split()]; MID = ["C_"+x for x in "whatch bsedan gsuv sedan mvan gsedan wsuv blue truck red".split()]
nm = lambda k: k[2:]
@functools.lru_cache(None)
def order(cut, n=70):
    """차로마다 차 순서. 앞뒤 3대 안, 옆 차로 같은 자리 ±2대 안에 같은 차 금지. 파랑·빨강·버스는 드물게"""
    r = np.random.default_rng({"c2": 21, "c4": 48}[cut]); o = [[] for _ in LX]; wt = {"blue": .35, "red": .35, "bus": .4, "kei": .5, "truck": .5, "van": .7}
    for i in range(n):
        for l in range(5):
            S = MID if l == 2 else SIDE; bad = {nm(x) for x in o[l][-3:]}|{nm(x) for d in (-1, 1) if 0 <= l+d < 5 for x in o[l+d][max(0, i-2):i+3]}
            if {"bus", "truck", "van"} & {nm(x) for j in range(5) for x in o[j][max(0, i-2):i+1]}: bad |= {"bus", "truck", "van"}
            if i < {"c2": 5, "c4": 0}[cut]: bad |= {"bus", "truck", "van"}      # 정체 컷의 맨 앞은 뒤가 보이게 낮은 차만
            c = [x for x in S if nm(x) not in bad] or [x for x in S if nm(x) not in {nm(y) for y in o[l][-2:]}]; p = np.array([wt.get(nm(x), 1.) for x in c]); o[l].append(c[r.choice(len(c), p=p/p.sum())])
    return o
Q = {}
def plate():
    if "p" not in Q: im = Image.open(os.path.join(M, "plate5_04.png")).convert("RGB").resize((round(768*K), HH), Image.LANCZOS); Q["p"] = np.asarray(im).astype(np.float32)[:, :W].copy()
    return Q["p"]
def lit(f, lb):
    """브레이크등 번짐"""
    if lb.max() < .02: return f
    s = lb[::4, ::4]; g = sum(gf(s, q)*a for q, a in ((1.6, .55), (6, .5), (20, .35))); g = zoom(g, 4, order=1)[:HH, :W]; core = gf(lb, 1.2)
    return f+g[..., None]*np.array((255, 42, 22), np.float32)*1.5+np.clip(core-.75, 0, 1)[..., None]*np.array((60, 120, 90), np.float32)
# ---- c2 정체 ----
T_W, LAG, MV = 1.45, .20, .62      # 물결 간격, 줄마다 늦는 시간, 한 번 움직이는 시간(초)
@functools.lru_cache(None)
def jam():
    """차마다 0~3초 위치와 등 밝기. 앞차 뒤 60cm 안으로는 못 들어간다"""
    r = np.random.default_rng(5); O = order("c2"); N = int(LEN["c2"]*FPS*4)+8; t = np.arange(N)/FPS/4; out = []
    for l in range(5):
        zs = []; z = 7.2+[-2.6, .6, 1.8, -1.2, 2.4][l]
        for k in O[l]: zs.append(z); z += load()[k][4]+r.choice([1.1, 1.6, 2.3, 3.0, 3.6])
        lead = None; tr = []
        for i in range(len(O[l])-1, -1, -1):
            k = O[l][i]; Lk = load()[k][4]; t0 = .10+(62-zs[i])/6.6*LAG+[.0, .09, .03, .12, .05][l]+r.uniform(-.03, .03); pos = np.full(N, zs[i]); br = np.full(N, .48); n0 = int(np.floor((-t0-MV)/T_W))-0
            for n in range(n0, n0+6):
                a = t0+n*T_W; d = r.uniform(1.5, 2.9); u = np.clip((t-a)/MV, 0, 1); e = np.where(u < .55, u*u/.55, 1-(1-u)**2/.45); base = d if a+MV <= 0 else 0
                if a+MV <= 0: continue
                pos += d*e-(d*np.interp(0, t, e) if a < 0 else 0); on = (t > a-.03) & (t < a+MV*.62); br[on] = 0; aft = t >= a+MV*.62; br[aft] = np.maximum(.48, 1.9*np.exp(-np.maximum(0, t[aft]-a-MV*.62-.16)/.30))
            if lead is not None: pos = np.minimum(pos, lead-Lk-.6)
            pos = np.maximum.accumulate(pos); lead = pos; tr.append((O[l][i], pos, br))
        out.append(tr)
    return out
NEAR = 34.
def paint(f, lb, L, green, pick):
    for z, l, k, b in sorted((x for x, ok in zip(L, pick) if ok and 0 < x[0] < 330), reverse=True): shadow(f, k, LX[l], z, 300); draw(f, lb, k, LX[l] > 1, LX[l], z, b, green, 300)
def shot(ts, cars, base, lamps, green):
    """셔터가 열린 동안의 여러 순간을 평균. 먼 차는 거의 안 움직이므로 한 번만 그려 투명 층으로 쓴다. 가까운 차·먼 차는 프레임마다 한 번만 나눈다(중간에 바뀌면 차가 비쳐 보인다)"""
    mid = cars(ts[len(ts)//2]); near = [x[0] < NEAR for x in mid]; far = np.zeros((HH, W, 4), np.float32); far[..., 3] = 1; lf = np.zeros((HH, W), np.float32) if lamps else None; paint(far, lf, mid, green, [not x for x in near]); o = 0
    for t in ts:
        f = base(t)*far[..., 3:]+far[..., :3]; lb = lf.copy() if lamps else None; paint(f, lb, cars(t), green, near); o = o+(lit(f, lb) if lamps else f)/len(ts)
    return o
def cars2(t): i = t*FPS*4; return [(float(np.interp(i, np.arange(len(p)), p)), l, k, float(np.interp(i, np.arange(len(b)), b))) for l in range(5) for k, p, b in jam()[l]]
def c2(ts): return shot(ts, cars2, lambda t: plate(), 1, 0)
# ---- c4 움직이는 길 ----
SPD = 9.; GP = 2.3; EDGE = [-8.55, -5.25, -1.75, 1.75, 5.25, 8.75]
@functools.lru_cache(None)
def slots():
    O = order("c4"); o = []
    for l in range(5):
        z = -48+[0, 2.7, 1.2, 4.1, .8][l]
        for k in O[l]: o.append((z, l, k)); z += load()[k][4]+GP
    return o
def base4():
    """점선을 지운 판 + 어두운 금속 느낌"""
    if "b" in Q: return Q["b"]
    p = plate(); y = (np.arange(HH)+.5)/K; yy = np.maximum(y-V.vy, 6); x = (np.arange(W)+.5)/K; cx = V.vx+V.kx*yy; X = (x[None]-cx[:, None])*HC/yy[:, None]; wd = .32+6/yy[:, None]*0
    m = np.zeros((HH, W), np.float32)
    for e in (-5.25, -1.75, 1.75, 5.25): m = np.maximum(m, (np.abs(X-e) < .30+3.*HC/yy[:, None]/1.0*.35).astype(np.float32))
    keep = 1-m; road = ((X > -8.7) & (X < 9.6) & (y[:, None] > V.vy+9)).astype(np.float32); a = np.stack([p[..., c] for c in range(3)], -1); n = gf(keep*road, (2, 22))+1e-4; s = np.stack([gf(a[..., c]*keep*road, (2, 22))/n for c in range(3)], -1)
    n2 = gf(road, (14, 40))+1e-4; s2 = np.stack([gf(s[..., c]*road, (14, 40))/n2 for c in range(3)], -1); R = (np.clip((X+8.62)/(HC/yy[:, None])*K+.5, 0, 1)*np.clip((8.85-X)/(HC/yy[:, None])*K+.5, 0, 1)*np.clip((y[:, None]-V.vy-30)/16, 0, 1)).astype(np.float32)
    metal = s2*np.array((.80, .84, .88), np.float32)*.92; Q["b"] = (p*(1-R[..., None])+metal*R[..., None]); Q["R"], Q["X"], Q["yy"] = R, X.astype(np.float32), yy.astype(np.float32); glow(); return Q["b"]
def road4(t):
    P = base4(); R, X, yy = Q["R"], Q["X"], Q["yy"]; z = F*HC/yy; dz = z/yy/K; q = z-SPD*t+4000*A.D; s = A.seam(q, dz, A.D, .07); lip = A.seam(q-.07, dz, A.D, .05); rib = A.seam(q, dz, .125, .04); i = np.floor(q/A.D); fade = np.clip(A.D/dz/2-.3, 0, 1); L = np.clip(np.floor((X+8.75)/3.5), 0, 4)
    tint = 1+(A.hsh(i[:, None]+L*31)-.5)*.15*fade[:, None]; m = tint*(1-.60*s[:, None])*(1-.05*(rib/.32)[:, None])+.34*lip[:, None]; f = P*(1+R*(m-1))[..., None].astype(np.float32)
    return f*Q["ga"]+Q["gb"]
def glow():
    """차로 가장자리 초록 선: 어두운 홈, 빛나는 심, 길에 번진 빛. 움직이지 않으므로 한 번만 계산"""
    X, yy = Q["X"], Q["yy"]; z = F*HC/yy; px = (HC/yy)[:, None]/K; a = np.ones((HH, W, 1), np.float32); b = np.zeros((HH, W, 3), np.float32); hz = np.exp(-z/260)[:, None]; top = np.clip((yy-30)/14, 0, 1)[:, None]
    for e in EDGE:
        d = np.abs(X-e); C_ = lambda w: np.clip((w-d)/px+.5, 0, 1)*np.minimum(1, 2*w/px); g = (1-.62*C_(.17)*top)[..., None]; a = a*g; b = b*g; c = (C_(.075)*top)[..., None]
        a = a*(1-c); b = b*(1-c)+c*(np.array((150, 255, 178), np.float32)*hz[..., None]+HAZE*(1-hz[..., None]))+((.30*np.exp(-d/.16)+.13*np.exp(-d/.60))*hz*top)[..., None]*np.array((38, 215, 95), np.float32)
    Q["ga"], Q["gb"] = a.astype(np.float32), b.astype(np.float32)
def c4(ts): return shot(ts, lambda t: [(z+SPD*t, l, k, 0) for z, l, k in slots()], road4, 0, 1)
def frame(a):
    n, i = a; S = {"c2": 4, "c4": 9}[n]; f = globals()[n]([i/FPS+k/S*.5/FPS for k in range(S)]); lum = f.mean(-1, keepdims=True); f = lum+(f-lum)*.97
    return A.grain(A.grain(f, i), 7000+i).clip(0, 255).round().astype("uint8")      # v1 보다 조금 센 입자를 판과 차에 똑같이
if __name__ == "__main__":
    n = sys.argv[1]
    if len(sys.argv) > 2:
        ix = [int(x) for x in sys.argv[2].split(",")]
        with Pool(min(12, len(ix))) as p: fs = p.map(frame, [(n, i) for i in ix], chunksize=1)
        for i, x in zip(ix, fs): Image.fromarray(x).save(os.path.join(sys.argv[3], "%s_%03d.png" % (n, i)))
        Image.fromarray(np.concatenate([np.asarray(Image.fromarray(x).resize((720, 1280), Image.LANCZOS)) for x in fs], 1)).save(os.path.join(sys.argv[3], "_%s.jpg" % n), quality=90)
    else:
        o = os.path.join(A.R, "영상", n+"_합성v2.mp4"); N = round(LEN[n]*FPS)
        e = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        with Pool(14) as p:
            for x in p.imap(frame, [(n, i) for i in range(N)]): e.stdin.write(x.tobytes())
        e.stdin.close(); e.wait(); print("완료", o, N)

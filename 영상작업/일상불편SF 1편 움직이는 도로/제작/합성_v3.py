# -*- coding: utf-8 -*-
"""v3: c3 의 흰 차만 새 가상의 차(재료\\v3\\side_fin_04)로 바꾼 판. python 합성_v3.py c3
움직이는 길 합성 (그래픽카드 안 씀). python 합성.py c3|c4|c5 [프레임번호,.. 미리보기]
배경 판은 고정, 길 이음새와 차는 같은 거리(m)만큼 함께 이동 → 바퀴가 안 돌고 차 간격이 절대 변하지 않는다. 결과 영상\\c4_합성.mp4"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter as gf, label
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); M = os.path.join(R, "재료"); K = 1920/1344; W0, H0 = 768, 1344; W, HH = 1080, 1920; FPS = 30
def load(n): return np.asarray(Image.open(os.path.join(M, n+".png")).convert("RGB")).astype(np.float32)
def plate(n, blur=0):
    im = Image.open(os.path.join(M, n+".png")).convert("RGB").resize((round(W0*K), round(H0*K)), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)[:HH, :W].copy()
def key(n):
    """초록 배경을 걷어 낸 차 그림 (미리 곱한 RGBA)"""
    a = load(n); k0 = a[..., 1]-np.maximum(a[..., 0], a[..., 2]); k = np.where(k0 > 9, k0/np.maximum(a[..., 1], 1), 0); bg = np.median(np.r_[k[:20].ravel(), k[-20:].ravel()])
    al = 1-np.clip((k/bg-.30)/.35, 0, 1); l, c = label(al > .5); s = np.bincount(l.ravel()); s[0] = 0; m = gf((l == s.argmax()).astype(np.float32), 2) > .05; al = np.clip(gf(al*m, 1.1)*1.6-.6, 0, 1)
    if n[:2] == "v3": from scipy.ndimage import binary_fill_holes as bf; al = np.maximum(al, gf(bf(al > .5).astype(np.float32), .7)*bf(al > .5))      # 휠·창에 비친 초록 때문에 뚫린 구멍을 메운다
    a[..., 1] = np.minimum(a[..., 1], (a[..., 0]+a[..., 2])/2*1.04+2); lum = a.mean(-1, keepdims=True); a = lum+(a-lum)*.82; ys, xs = np.where(al > .5); b = (xs.min()-2, ys.min()-2, xs.max()+3, ys.max()+2)
    return np.concatenate([a*al[..., None], al[..., None]*255], -1)[b[1]:b[3], b[0]:b[2]].clip(0, 255), b
def pim(a): return Image.fromarray(a.round().astype("uint8"), "RGBA")
def over(f, im, x, y, dim=1., haze=0., hc=(205, 182, 165), clip=None):
    """im(미리 곱한 RGBA)을 왼쪽 위 (x,y)에 얹는다"""
    s = np.asarray(im).astype(np.float32); x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x+s.shape[1]), min(HH, y+s.shape[0])
    if x1 <= x0 or y1 <= y0: return
    s = s[y0-y:y1-y, x0-x:x1-x]; a = s[..., 3:]/255; c = s[..., :3]*dim*(1-haze)+np.array(hc, np.float32)*haze*a
    if clip is not None: m = clip[y0:y1, x0:x1, None]; a = a*m; c = c*m
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1]*(1-a)+c
def sub(im, w, h, x, y):
    """소수점 위치까지 맞춰 크기 바꾸기 → (그림, 정수 x, 정수 y)"""
    x0, y0 = int(np.floor(x)), int(np.floor(y)); ow, oh = int(np.ceil(x+w))-x0+1, int(np.ceil(y+h))-y0+1; sx, sy = im.width/w, im.height/h
    if sx > 2 or sy > 2:
        r = min(im.width, max(1, int(np.ceil(w))*2)), min(im.height, max(1, int(np.ceil(h))*2)); im = im.resize(r, Image.BOX); sx, sy = im.width/w, im.height/h
    p = Image.new("RGBA", (im.width+4, im.height+4)); p.paste(im, (2, 2))
    return p.transform((ow, oh), Image.AFFINE, (sx, 0, 2-(x-x0)*sx, 0, sy, 2-(y-y0)*sy), Image.BILINEAR), x0, y0
def shade(f, poly, r, g, clip=None):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]; q = int(r*3)+2; x0, y0 = int(max(min(xs), -500))-q, int(max(min(ys), -500))-q; w, h = int(min(max(xs), W+500))+q-x0, int(min(max(ys), HH+500))+q-y0
    if w < 2 or h < 2 or x0 > W or y0 > HH or x0+w < 0 or y0+h < 0: return
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).polygon([(a-x0, b-y0) for a, b in poly], fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(max(.4, r)))).astype(np.float32)/255*g
    a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0+w), min(HH, y0+h)
    if a1 <= a0 or b1 <= b0: return
    m = m[b0-y0:b1-y0, a0-x0:a1-x0, None]
    if clip is not None: m = m*clip[b0:b1, a0:a1, None]
    f[b0:b1, a0:a1] *= 1-m
def seam(z, dz, D, w):
    """[z±dz/2] 구간에서 이음새(폭 w, 간격 D)가 차지하는 비율. 멀어져도 깜박이지 않는다"""
    F = lambda q: np.floor(q/D)*w+np.minimum(q-np.floor(q/D)*D, w)
    return (F(z+dz/2)-F(z-dz/2))/dz
hsh = lambda i: (np.sin(i*127.1+3.7)*43758.5453) % 1
D = 1.75; GAP = 7.0
# 이름: (폭 m, [(그림 세로 비율 지점, 깊이 m, 높이 m)...] 아래→위)
CARS = {"rc_white_02": (1.80, [(0, 0, 0), (.778, .35, 1.47), (1, 2.6, 1.46)]), "rc_gray_01": (1.84, [(0, 0, 0), (.42, .15, .98), (.79, 1.5, 1.42), (1, 2.9, 1.42)]),
 "rl_navy_02": (1.86, [(0, 0, 0), (.426, .35, 1.6), (.87, 3.0, 1.55), (1, 4.3, 1.0)]), "rl_red_01": (1.80, [(0, 0, 0), (.496, .35, 1.5), (.90, 2.9, 1.46), (1, 4.1, 1.0)]),
 "rl_silver_01": (1.82, [(0, 0, 0), (.40, .15, .98), (.64, 1.3, 1.42), (.93, 3.1, 1.4), (1, 4.4, .95)]), "rl_van_02": (1.92, [(0, 0, 0), (.487, .15, 1.95), (1, 4.2, 1.9)])}
SP = None
def sprites():
    global SP
    if SP is None:
        SP = {}
        for n in CARS: a, b = key(n); SP[n] = pim(a)
    return SP
class View:
    """소실점 (vx,vy), 카메라 높이 Hc, 초점 F (판 좌표계, 픽셀)"""
    def __init__(s, vx, vy, Hc, F, kx=0.): s.vx, s.vy, s.Hc, s.F, s.kx = vx, vy, Hc, F, kx
    def p(s, X, z, h=0): y = s.vy+s.F*(s.Hc-h)/z; return ((s.vx+s.kx*(s.F*s.Hc/z)+s.F*X/z)*K, y*K)
def road(P, V, half, t, v, lanes, clip=None):
    """판 위에 이음새·판 밝기 차이·잔홈을 곱한다. P 는 (HH,W,3)"""
    y = (np.arange(HH)+.5)/K; ok = y > V.vy+12; yy = np.where(ok, y-V.vy, 1e3); z = V.F*V.Hc/yy; dz = z/yy/K; q = z-v*t+4000*D
    s = seam(q, dz, D, .07); lip = seam(q-.07, dz, D, .05); rib = seam(q, dz, .125, .04); i = np.floor(q/D); fade = np.clip(D/dz/2-.3, 0, 1)
    x = (np.arange(W)+.5)/K; cx = V.vx+V.kx*yy; X = (x[None]-cx[:, None])*z[:, None]/V.F; L = np.clip(np.floor((X+half)/(2*half)*lanes), 0, lanes-1)
    tint = 1+(hsh(i[:, None]+L*31)-.5)*.16*fade[:, None]
    m = tint*(1-.62*s[:, None])*(1-.045*(rib/.32)[:, None])+.38*lip[:, None]
    e = np.clip((half-.10-np.abs(X))*V.F/z[:, None]*K, 0, 1)*ok[:, None]; g = P[..., 1]-np.maximum(P[..., 0], P[..., 2]); e = e*(1-np.clip((gf(g, 1)-6)/14, 0, 1))
    if clip is not None: e = e*clip
    return P*(1+e*(m-1))[..., None]
def cars(f, V, order, xs, t, v, far, z0=0., clip=None, dimf=None):
    SPR = sprites(); todo = []
    for li, X in enumerate(xs):
        a = v*t+z0; n0 = int(np.floor((2.-a)/GAP)); n1 = int((far-a)/GAP)+1
        for n in range(n0, n1): z = n*GAP+a; todo.append((z, X, order[li][n % len(order[li])])) if z > 2 else None
    for z, X, n in sorted(todo, reverse=True):
        wd, pts = CARS[n]; im = SPR[n]; hz = float(1-np.exp(-z/420)); dm = .84*(dimf(z) if dimf else 1); s = V.F/z*K
        if V.p(X, z+4.4, 2)[1] > HH+20: continue
        shade(f, [V.p(X-1.0, z-.1), V.p(X+1.0, z-.1), V.p(X+.95, z+4.3), V.p(X-.95, z+4.3)], .16*s, .62*(1-hz), clip)
        shade(f, [V.p(X-.88, z+.05), V.p(X+.88, z+.05), V.p(X+.85, z+.9), V.p(X-.85, z+.9)], .05*s, .6*(1-hz), clip)
        cx = V.p(X, z)[0]; w = wd*s*im.width/im.width; ph = im.height
        for (f0, d0, h0), (f1, d1, h1) in zip(pts, pts[1:]):   # 뒷면·지붕·보닛을 따로 늘려 거리마다 보이는 각도를 맞춘다
            yb, yt = V.p(X, z+d0, h0)[1], V.p(X, z+d1, h1)[1]
            if yb-yt < .5: continue
            c = im.crop((0, round(ph*(1-f1)), im.width, round(ph*(1-f0)))); a, x0, y0 = sub(c, w, yb-yt+.6, cx-w/2, yt); over(f, a, x0, y0, dm, hz, clip=clip)
G = {}
def grain(f, i): r = np.random.default_rng(i); g = gf(r.normal(0, 1, (HH//2+1, W//2+1)), .6).repeat(2, 0).repeat(2, 1)[:HH, :W]; return f+(g*2.4)[..., None]
O4 = [["rl_navy_02", "rl_silver_01", "rc_gray_01", "rl_van_02", "rl_red_01", "rc_gray_01", "rl_silver_01"], ["rc_gray_01", "rl_red_01", "rc_white_02", "rl_navy_02", "rl_silver_01", "rc_gray_01"], ["rl_silver_01", "rc_gray_01", "rl_navy_02", "rl_red_01", "rl_silver_01", "rl_van_02", "rl_navy_02"]]
def c4(t):
    V = View(394, 93, 8.96, 1700, .0165); v = 9.
    if "c4" not in G: p = plate("c4plate_01"); q = p[120:240]; bl = np.clip((q[..., 2:]-q[..., :1]-35)/40, 0, 1); q[:] = q*(1-bl)+bl*(q.mean(-1, keepdims=True)*.5+75); G["c4"] = p
    f = road(G["c4"], V, 5.25, t, v, 3); cars(f, V, O4, [-3.5, 0, 3.5], t, v, 300, 3.5); return f
O5 = [["rl_van_02", "rc_gray_01", "rl_red_01", "rl_silver_01", "rl_navy_02", "rc_gray_01", "rl_silver_01"], ["rl_silver_01", "rl_navy_02", "rc_gray_01", "rl_red_01", "rl_silver_01"], ["rl_red_01", "rc_white_02", "rl_silver_01", "rl_navy_02"], ["rl_navy_02", "rl_silver_01", "rc_gray_01"]]
def c5(t):
    V = View(376, 566, 18.2, 1700, .005); v = 9.; yy, xx = np.mgrid[0:HH, 0:W]/K
    if "c5" not in G: p = plate("c5plate_01"); q = p[838:986]; g = q[..., 1]; o = np.maximum(q[..., 0], q[..., 2])*1.04; kk = np.clip((g-120)/50, 0, 1); q[..., 1] = np.where(g > o, o+(g-o)*np.maximum(kk, .12), g); G["c5"] = p; G["m5"] = np.clip((yy-(680.5+xx*.0105))*K, 0, 1).astype(np.float32); G["d5"] = np.clip(((588.5+xx*.0095)-yy)*K, 0, 1).astype(np.float32)
    f = road(G["c5"], V, 7.0, t, v, 4, G["m5"]); cars(f, V, O5, [-5.25, -1.75, 1.75, 5.25], t, v, 260, 2., G["m5"], lambda z: 1-.35*np.exp(-((z-110)/28)**2))
    s = 23.; spr = side()   # 다리 위 차: 난간 뒤에서 옆으로 같은 간격으로 이동
    for n in range(-14, 12):
        X = n*GAP+v*t; nm = SO[n % len(SO)]; im, L = spr[nm]; x = 376+X*s
        if -150 < x < 900: w = L*s; h = w*im.height/im.width; yb = 589+x*.0095+3; a, x0, y0 = sub(im, w*K, h*K, x*K, (yb-h)*K); over(f, a, x0, y0, .80, .08, clip=G["d5"])
    k = Image.new("L", (W*2, 200)); d = ImageDraw.Draw(k); y0 = 780
    for a, b, w in ((568.5, 573.3, 1.9), (579, 586, 1.5)): d.line([(0, (a*K-y0)*2), (W*2, (b*K-y0)*2)], fill=255, width=round(w*K*2))
    for x in (51, 143, 236, 336, 440, 533, 630, 714): d.line([(x*K*2, ((568.5+x*.006)*K-y0)*2), (x*K*2, ((589+x*.0095)*K-y0)*2)], fill=255, width=round(2*K*2))
    a = np.asarray(k.resize((W, 100), Image.BOX)).astype(np.float32)[..., None]/255; f[y0:y0+100] = f[y0:y0+100]*(1-a)+np.array((66, 74, 80), np.float32)*a; return f
SIDE = {"v3/side_fin_04": 3.95, "side_gray_01": 4.6, "side_red_02": 4.3, "side_blue_01": 4.7}; SO = ["v3/side_fin_04", "side_gray_01", "side_red_02", "side_blue_01"]; SS = None
def side():
    global SS
    if SS is None: SS = {n: (pim(key(n)[0]), L) for n, L in SIDE.items()}
    return SS
def c3(t):
    """길 높이에서 본 옆모습. 0.35초 초록 선이 켜지며 달려감 → 0.95초부터 길이 차를 싣고 출발"""
    if "c3" not in G:
        p = plate("c3plate_01"); y = np.arange(HH)/K; b = np.stack([gf(p[..., k], 5) for k in range(3)], -1); w = np.clip((430-y)/30, 0, 1)[:, None, None]; G["c3"] = p*(1-w)+b*w
    P = G["c3"]; vy, Hc, vx = 300., 1.42, 384.; yy = ((np.arange(HH)+.5)/K-vy)[:, None]; xx = ((np.arange(W)+.5)/K-vx)[None]; tm = max(0, t-.95); d = .5*4.4*tm**2 if tm < 1.0 else 2.2+4.4*(tm-1.0)
    yn, yf = 962., 500.; bel = np.clip((yn-vy-yy)*K, 0, 1)*np.clip((yy-yf+vy)*K, 0, 1); m = Hc/np.maximum(yy, 50); X = xx*m; q = X-d+400*D; dz = m/K+1e-6
    front = -2.2+(t-.35)*9; lit = np.clip((front-X)/.5, 0, 1)*(t > .3); s, lip = seam(q, dz, D, .035), seam(q-.035, dz, D, .02); rib = seam(q, dz, .125, .035); op = np.clip(.25+lit, 0, 1)
    f = P*(1+bel*((1-.8*s*op)*(1-.055*rib/.28*op)*(1+(hsh(np.floor(q/D))-.5)*.12*op)*.86+.5*lip*op-1))[..., None]
    def line(f, y0, wd):
        c = (yy+vy-y0); core = np.clip((wd-np.abs(c))*K, 0, 1)*lit; gl = np.exp(-np.abs(c)/(wd*5))*lit*.42; base = np.clip((wd+2-np.abs(c))*K, 0, 1)*np.ones_like(X); f = f*(1-.7*base)[..., None]
        return f*(1-core)[..., None]+(core[..., None]*np.array((150, 255, 175), np.float32)+gl[..., None]*np.array((40, 225, 95), np.float32))
    f = line(f, 505, 1.6); s = (790-vy)/Hc; spr = side(); lt = float(np.clip((t-.45)/.25, 0, 1))
    for n in range(-3, 3):
        nm = SO[(-n) % 4]; im, L = spr[nm]; new = nm[:2] == "v3"; wh = (.14, .857) if new else (.18, .82); x = 384-L*(.84 if new else .80)*s+(n*GAP+d)*s; w, h = L*s, L*s*im.height/im.width
        if x > W0 or x+w < 0: continue
        for a, b, g in ((0, 1, .75),): shade(f, [((x+.05*w)*K, 800*K), ((x+.95*w)*K, 800*K), ((x+.93*w)*K, 640*K), ((x+.07*w)*K, 640*K)], 16*K, g)
        for c in wh: shade(f, [((x+(c-.055)*w)*K, 800*K), ((x+(c+.055)*w)*K, 800*K), ((x+(c+.05)*w)*K, 778*K), ((x+(c-.05)*w)*K, 778*K)], 5*K, .8)
        a, x0, y0 = sub(im, w*K, h*K, x*K, (797-h)*K); r = np.asarray(a).astype(np.float32); u = np.clip((np.arange(r.shape[0])/r.shape[0]-.55)/.45, 0, 1)[:, None]*lt*r[..., 3]/255; r[..., 1] += u*15; r[..., 0] += u*4; r[..., 2] += u*10
        over(f, r.clip(0, 255), x0, y0, .92)
    return line(f, 958, 5)
LEN = {"c3": 2.8, "c4": 4.6, "c5": 3.6}
def frame(a):
    n, i = a; S = {"c3": 9 if i > 28 else 1, "c4": 6, "c5": 4}[n]; f = sum(globals()[n](i/FPS+k/S*.5/FPS) for k in range(S))/S
    if n == "c5": f = np.asarray(Image.fromarray(f.clip(0, 255).round().astype("uint8")).crop((66, 240, 1011, 1920)).resize((W, HH), Image.LANCZOS)).astype(np.float32)
    if n == "c3": f = f*np.array((.92, .86, .81), np.float32)
    return grain(f, i).clip(0, 255).round().astype("uint8")
if __name__ == "__main__":
    n = sys.argv[1]
    if len(sys.argv) > 2:
        ix = [int(x) for x in sys.argv[2].split(",")]
        with Pool(len(ix)) as p: fs = p.map(frame, [(n, i) for i in ix])
        Image.fromarray(np.concatenate([np.asarray(Image.fromarray(x).resize((720, 1280), Image.LANCZOS)) for x in fs], 1)).save(os.path.join(H, "_%s_v3.jpg" % n), quality=90)
    else:
        o = os.path.join(R, "영상", n+"_합성v3.mp4"); N = round(LEN[n]*FPS)
        e = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        with Pool(8) as p:
            for x in p.imap(frame, [(n, i) for i in range(N)]): e.stdin.write(x.tobytes())
        e.stdin.close(); e.wait(); print("완료", o, N)

# -*- coding: utf-8 -*-
"""2편 합성 (그래픽카드 안 씀). python 합성.py c3|c4|c6 [초,초,.. 미리보기 이름]
같은 캡슐(재료\\podm_02)과 같은 드론(재료\\dr_01)을 모든 컷에 쓴다. 드론은 앞쪽 부품과 뒤쪽 부품을 나눠 캡슐이 그 사이에 들어간다. 결과 영상\\c3_합성.mp4"""
import sys, os, subprocess, functools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from scipy.special import erf
from scipy.ndimage import map_coordinates
from 합치기 import *
FPS = 30; LEN = {"c3": 3.9, "c4": 5.0, "c6": 3.0}; SUB = {"c3": 5, "c4": 5, "c6": 5}; DR = 1.72; TOP = 78      # 드론 폭/캡슐 폭, 드론 그림에서 캡슐 지붕이 닿는 줄
cl = lambda x, a=0., b=1.: float(np.clip(x, a, b)); ss = lambda x: cl(x)**2*(3-2*cl(x))
@functools.lru_cache(None)
def pod(): p, _ = key(M+"/podm_02.png", 1); return p.astype(np.float32)
@functools.lru_cache(None)
def drone():
    a, D = key(M+"/dr_01.png", 0); f = gf(np.asarray(Image.open(M+"/드론틀_앞.png")).astype(np.float32)[D[1]:D[3], D[0]:D[2]]/255, .8)[..., None]; return (a*(1-f)).astype(np.float32), (a*f).astype(np.float32)
@functools.lru_cache(None)
def toned(kind, which):
    """장면 빛에 맞춘 색. kind: 거리/하늘/바닷가"""
    s = (pod() if which == "p" else drone()[which]).copy(); n = s.shape[0]; v = np.linspace(0, 1, n)[:, None, None]
    if which == "p": g = {"c3": np.array((.80, .82, .87))*(1.03-.20*v), "c6": np.array((1.03, 1.02, 1.0))*(1.02-.10*v)+np.array((.05, .035, .0))*np.clip(v-.6, 0, 1), "c4": 1.}[kind]
    else: g = {"c3": np.array((1.0, 1.02, 1.08)), "c6": np.array((1.42, 1.38, 1.30)), "c4": np.array((1.3, 1.34, 1.42))}[kind]
    s[..., :3] = np.minimum(s[..., :3]*g, s[..., 3:]); return s.astype(np.float32)
def spin(t, i): return 1+.0*t      # 날개는 그림 속 흐린 원판. 떨림은 위치로 준다
def drones(f, kind, layer, cx, roof, pw, t, a=1.):
    """pw 폭 캡슐의 지붕 높이 roof 에 맞춰 드론의 앞(1)/뒤(0) 부품을 얹는다"""
    s = toned(kind, layer); w = pw*DR; k = w/s.shape[1]; j = .35*np.sin(t*2*np.pi*13)*k*2; put(f, s, cx-w/2, roof-TOP*k+j, w, s.shape[0]*k, a)
def shade(f, cx, cy, hw, hh, sx, sy, g):
    """바닥 그림자: 가로세로로 부드럽게 끝나는 네모"""
    y0, y1 = max(0, int(cy-hh-3*sy)), min(HH, int(cy+hh+3*sy)); y, x = np.arange(y0, y1)[:, None], np.arange(W)[None]
    e = lambda q, h, s: .5*(erf((q+h)/s/1.414)-erf((q-h)/s/1.414)); f[y0:y1] *= (1-g*e(x-cx, hw, sx)*e(y-cy, hh, sy))[..., None]
@functools.lru_cache(None)
def noise(seed, sy, sx, h=1024, w=4096):
    n = gf(np.random.default_rng(seed).normal(0, 1, (h//4, w//4)), (sy/4, sx/4), mode="wrap")+.45*gf(np.random.default_rng(seed+1).normal(0, 1, (h//4, w//4)), (sy/12, sx/12), mode="wrap")*.33; n = (n-n.mean())/n.std(); return n.repeat(4, 0).repeat(4, 1).astype(np.float32)
def smooth(a): return gf(a, 2.5)
def dust(f, cx, gy, t, col, amp, reach):
    """날개 바람에 밀려 바깥으로 흐르는 먼지·모래"""
    if amp < .004: return
    h = 330; y0 = int(gy-h*.72); n = noise(3, 34, 60); x = np.arange(0, W, 2); y = np.arange(0, h, 2); d = np.abs(x-cx); sgn = 1
    r = np.sqrt(np.maximum(d, 1)); X = (r*26*2-t*900)[None]+np.where(x < cx, 1700, 0)[None]; Y = (y[:, None]*1.4+40*np.sin(t*2)+X*.1); q = map_coordinates(n, [np.broadcast_to(Y, (len(y), len(x))) % 1023, np.broadcast_to(X, (len(y), len(x))) % 4095], order=1)
    up = (h*.72-y)[:, None]; lift = 26+.22*d[None]; prof = np.exp(-np.maximum(up, 0)/lift)*np.exp(-np.maximum(-up, 0)/40); fine = map_coordinates(noise(41, 14, 22), [np.broadcast_to(Y*1.6, (len(y), len(x))) % 1023, np.broadcast_to(X*1.5, (len(y), len(x))) % 4095], order=1); a = np.clip(.42+.20*q+.10*fine, 0, 1.2)*prof*np.exp(-(np.maximum(d-reach, 0)/170)**2)[None]*(1/(1+np.exp(-(d-250)/38)))[None]*amp
    a = gf(a, 1.5).repeat(2, 0).repeat(2, 1)[:h, :W, None].clip(0, .9); y1 = min(HH, y0+h); f[y0:y1] = f[y0:y1]*(1-a[:y1-y0])+np.array(col, np.float32)*a[:y1-y0]
def sway(P, mask, t, ax, ay, per):
    """나뭇잎 흔들림: 초록 부분만 조금씩 밀어 준다"""
    ys, xs = np.where(mask > .02); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32); m = mask[y0:y1, x0:x1]
    p = x/per+y/(per*1.7); dx = ax*m*(np.sin(p*6.28-t*9)+.6*np.sin(p*14+t*13)); dy = ay*m*(np.sin(p*8+t*10)+.5*np.sin(p*17-t*15)); o = P.copy()
    for c in range(3): o[y0:y1, x0:x1, c] = map_coordinates(P[..., c], [np.clip(y+dy, 0, HH-1), np.clip(x+dx, 0, W-1)], order=1)
    return o
def greens(P, y0, y1, k=8, s=5): g = (P[..., 1]-np.maximum(P[..., 0]*.96, P[..., 2]) > k).astype(np.float32); g[:y0] = 0; g[y1:] = 0; return np.clip(gf(g, s)*2.2, 0, 1)
G = {}
# ---- c3 거리에서 철컥 ----
SH3 = 270; SH6 = 120
def c3(t, tb):
    if "c3" not in G:
        im = Image.open(M+"/street_01.png").convert("RGB").resize((W, HH), Image.LANCZOS); a = np.asarray(im).astype(np.float32); s = 230; sky = np.asarray(im.crop((0, 0, W, s)).resize((W, s+SH3), Image.BICUBIC)).astype(np.float32); G["c3"] = np.concatenate([sky, a[s:HH-SH3]]); m = greens(G["c3"], 500, 1105, 6)*np.clip((1095-np.arange(HH)[:, None])/60, 0, 1); G["g3"] = m
    T1, T2 = 1.10, 1.50; pw = 600; k = pw/pod().shape[1]; ph = pod().shape[0]*k; gy = 1190+SH3; cx = 541
    hit = max(0, t-T1); sk = 6*np.exp(-hit/.07)*np.sin(hit*2*np.pi*13)*(t > T1); up = .5*560*max(0, t-T2)**2+6*ss((t-T2)*4); dd = 1330*max(0, 1-t/T1)**1.55; wind = cl((t-.45)/.7)*(1-cl((up-500)/900))
    f = sway(G["c3"], G["g3"], tb, 1.0+3.2*wind, .6+1.6*wind, 90); hgt = cl(up/420)
    shade(f, cx, gy-8, pw*.44+up*.05, 15+up*.02, 14+up*.10, 9+up*.05, .72*(1-hgt)**1.3+.10*(1-cl(up/1100))); shade(f, cx, gy-3, pw*.40, 4, 9, 4, .75*max(0, 1-up/14)); shade(f, cx, gy+16, pw*.62, 26, 70, 22, .20*(1-cl((dd-0)/900))*(1-hgt)); shade(f, cx-10, gy+10, pw*.45, 17, 24, 13, .42*(1-hgt)**2)
    roof = gy-ph-up+sk; sx = 2.5*np.sin(t*3.1)*cl(up/80); drones(f, "c3", 0, cx+sx, roof-dd, pw, t); put(f, toned("c3", "p"), cx-pw/2+sx, roof, pw, ph)
    if dd < 260: q = f[int(max(0, roof)):int(max(0, roof))+34, 260:822]; q *= 1-.30*(1-dd/260)*np.linspace(1, 0, q.shape[0])[:, None, None] if q.shape[0] else 1
    drones(f, "c3", 1, cx+sx, roof-dd, pw, t)
    if t > T1: g = np.exp(-hit/.35)*.9+.25; glow(f, cx+sx, roof+6, 95, 10, (255, 150, 60), g)
    dust(f, cx, gy, tb, (158, 153, 148), .50*wind, 360); return f
def glow(f, x, y, w, h, c, g):
    x0, x1, y0, y1 = max(0, int(x-w*2.2)), min(W, int(x+w*2.2)), max(0, int(y-h*7)), min(HH, int(y+h*7))
    if y1 <= y0: return
    Y, X = np.mgrid[y0:y1, x0:x1]; a = np.exp(-(np.maximum(np.abs(X-x)-w*.6, 0)/(w*.35))**2-((Y-y)/(h*2.6))**2)*g*.55; f[y0:y1, x0:x1] += a[..., None]*np.array(c, np.float32)
# ---- c6 바닷가 착륙 ----
def c6(t, tb):
    if "c6" not in G:
        a = np.asarray(Image.open(R+"/그림/c6bg_04.png").convert("RGB").resize((W, HH), Image.LANCZOS)).astype(np.float32); a = np.concatenate([np.asarray(Image.fromarray(a[:60].round().astype("uint8")).resize((W, 60+SH6), Image.BICUBIC)).astype(np.float32), a[60:HH-SH6]]); G["c6"] = a; m = greens(a, 60, 985+SH6, 10, 7); G["g6"] = m; s = np.zeros((HH, W), np.float32); s[865+SH6:958+SH6] = 1; G["s6"] = gf(s, (4, 0))*(1-m)
    TL = 1.85; pw = 610; k = pw/pod().shape[1]; ph = pod().shape[0]*k; gy = 1490; cx = 545; u = cl(t/TL); h = 760*(1-u)**1.75+34*(1-u); hit = max(0, t-TL); sk = 3.5*np.exp(-hit/.09)*np.sin(hit*2*np.pi*7)*(t > TL)
    wind = cl(1.15-h/620)*(1-.45*cl(hit/1.0)); f = sway(G["c6"], G["g6"], tb, 2+6*wind, 1.5+4*wind, 150); y, x = np.mgrid[850+SH6:975+SH6, 0:W].astype(np.float32); m = G["s6"][850+SH6:975+SH6]; d = m*(1.8*np.sin(y*.55-tb*5+3*np.sin(x*.011+tb))+1.0*np.sin(x*.05+tb*6))
    for c in range(3): f[850+SH6:975+SH6, :, c] = map_coordinates(f[..., c], [y+d, x+d*.8], order=1)
    b = 5+h*.055; ox = -.16*h; shade(f, cx+ox-8, gy-6-h*.02, pw*.47, 27, b*1.6, b*.8, .66-.32*cl(h/760)); 
    for e in (-1, 1): shade(f, cx+ox+e*pw*.70, gy-4-h*.02, pw*.14, 17, b*1.6+6, b*.8+3, .46-.22*cl(h/760))
    shade(f, cx, gy-2, pw*.41, 4, 9, 4, .7*max(0, 1-h/10)); roof = gy+5-ph-h+sk; sx = 5*np.sin(t*2.3+1)*cl(h/200); drones(f, "c6", 0, cx+sx, roof, pw, t); s = toned("c6", "p")
    v = np.ones(s.shape[0]); v = np.where(np.arange(s.shape[0]) > s.shape[0]-1-11/k, np.clip((s.shape[0]-3/k-np.arange(s.shape[0]))/(8/k), 0, 1), 1)[:, None, None] if h < 3 else 1; put(f, s*v if h < 3 else s, cx-pw/2+sx, roof, pw, ph); drones(f, "c6", 1, cx+sx, roof, pw, t)
    dust(f, cx, gy, tb, (216, 194, 160), 1.7*wind, 470); return f
# ---- c4 비행기 배에 쏙 ----
PX, PW, = 640, 392
@functools.lru_cache(None)
def plane():
    """날개·창이 있는 비행기 + 캡슐과 똑같은 모양의 빈칸"""
    a = rd(M+"/planeh_01.png"); k = np.clip((a[..., 1]-np.maximum(a[..., 0], a[..., 2]))/np.maximum(a[..., 1], 1), 0, 1); b = np.median(k[:50]); al = np.clip(gf(1-np.clip((k/b-.2)/.4, 0, 1), .8)*1.5-.5, 0, 1); a[..., 1] = np.minimum(a[..., 1], (a[..., 0]+a[..., 2])/2*1.01+1)
    ph = PW*pod().shape[0]/pod().shape[1]; ys = [np.where(al[600:, x] > .5)[0].max()+600 for x in range(PX-120, PX+150)]; by = float(np.median(ys)); s = 2; A = np.asarray(Image.fromarray(np.concatenate([a, al[..., None]*255], -1).clip(0, 255).round().astype("uint8"), "RGBA").resize((1088*s, 1920*s), Image.BICUBIC)).astype(np.float32); al = A[..., 3:]/255; A = np.concatenate([A[..., :3]*al, A[..., 3:]], -1)
    prof = gf(np.asarray([a[int(y), PX-170:PX+170].mean(0) for y in np.linspace(by-ph-6, by-10, 60)]), (4, 0))/236; return A, by, ph, prof
@functools.lru_cache(None)
def bay():
    """빈칸 속: 어두운 안쪽 벽, 세로 뼈대, 천장 레일과 받는 걸쇠 / 테두리 주황 선 (캡슐 그림 크기에 맞춤, 가장자리 40px 여유)"""
    m = np.pad(pod()[..., 3]/255, 40); h, w = m.shape; o = np.clip(gf(m, 5)*3, 0, 1); y, x = np.mgrid[0:h, 0:w].astype(np.float32); p = m[40:-40, 40:-40]; bw, bh = round(p.shape[1]*.84), round(p.shape[0]*.80); b = np.zeros((h, w), np.float32); x0, y0 = (w-bw)//2, h-40-bh
    b[y0:y0+bh, x0:x0+bw] = np.asarray(Image.fromarray(p.astype(np.float32)).resize((bw, bh), Image.BILINEAR)); b[h-60:, x0+30:x0+bw-30] = 1; b = gf(b, 1.2)      # 안쪽 벽은 작고 멀리: 천장과 옆벽이 보인다
    c = 74-34*(y-y0)/bh+14*np.exp(-((x-w/2)/380)**2)
    for r in range(x0+90, x0+bw-40, 140): c = c+20*np.exp(-((x-r)/5)**2)-16*np.exp(-((x-r-11)/7)**2)
    c = c-26*np.exp(-((y-y0)/14)**2); side = 30+26*np.abs(x-w/2)/(w/2); top = np.clip(1-(y-40)/(y0-40+1e-6), 0, 1); ce = 62+62*np.exp(-((y-(40+y0)/2)/13)**2)*np.clip((360-np.abs(x-w/2))/50, 0, 1); wall = np.where(np.abs(x-w/2)*.16/.5/w*(y0-40)*2.0 < (y0-y), ce, side); wall = gf(wall, 1.5)
    c = wall*(1-b)+c*b; q = np.stack([c*.97, c, c*1.07], -1)+(1-b)[..., None]*np.clip((ce-70)/54, 0, 1)[..., None]*np.array((60, 38, 10))*(y < y0)[..., None]
    for r in (290, 420, w-420, w-290): k = np.clip(np.minimum(21-np.abs(x-r), 17-np.abs(y-(y0-6)))/3, 0, 1)[..., None]; q = q*(1-k)+(np.array((128, 132, 140))-1.6*np.clip(y-y0+20, 0, 40)[..., None])*k      # 받는 걸쇠 4개
    sh = gf(1-m, 9)[..., None]; q = q*(1-.55*np.clip(sh*1.6, 0, 1)); q = np.concatenate([q*o[..., None], o[..., None]*255], -1).clip(0, 255).astype(np.float32)
    e = np.clip(gf(m, 6.5)*4, 0, 1)-np.clip((gf(m, 2.5)-.5)*2.2, 0, 1); e = np.clip(e, 0, 1)*np.clip((h-58-y)/20, 0, 1); return q, e.astype(np.float32)
@functools.lru_cache(None)
def clouds():
    """뒤 하늘(좌우가 이어지게 거울로 붙임)과 앞쪽 구름 덩이"""
    im = Image.open(M+"/skyb_04.png").convert("RGB"); hz = 432; low = im.crop((0, hz, 1920, 1088)).resize((2304, 860), Image.LANCZOS); up = im.crop((0, 0, 1920, hz)).resize((2304, 1280), Image.BICUBIC); a = np.concatenate([np.asarray(up), np.asarray(low)]).astype(np.float32); a[:1240] = gf(a[:1240], (2, 6, 0)); a = np.concatenate([a, a[:, ::-1]], 1)
    b = np.asarray(Image.open(M+"/skyb_03.png").convert("RGB").crop((0, 560, 1920, 1088)).resize((2600, 715), Image.LANCZOS)).astype(np.float32); n = noise(9, 40, 120)[:715, :2600]; al = np.clip((np.arange(715)[:, None]-190+60*n)/230, 0, 1)*np.clip((b.mean(-1)-120)/70, 0, 1); b = np.concatenate([b*al[..., None], al[..., None]*255], -1); b = np.concatenate([b, b[:, ::-1]], 1); return a, b.astype(np.float32)
def scroll(a, off, y0, h): i = int(np.floor(off)); q = off-i; ix = (np.arange(W+1)+i) % a.shape[1]; s = a[y0:y0+h][:, ix]; return s[:, :-1]*(1-q)+s[:, 1:]*q
def c4(t, tb):
    TA, TB, TC = 1.75, 1.90, 2.28; A, by, ph, prof = plane(); bg, fg = clouds(); hit = max(0, t-TC); sh = 7*np.exp(-hit/.075)*np.sin(hit*2*np.pi*12)*(t > TC)
    u = ss((t-.15)/1.75); z = 1+.50*u-.50*ss((t-3.05)/1.6); bob = 5*np.sin(t*1.7); fx = 544+(PX-10-544)*ss((z-1)/.5); fy = 1010+(by+15-1010)*ss((z-1)/.5); X = lambda x: 540+(x-fx)*z; Y = lambda y: 985+(y-fy)*z+(bob+sh)*z
    zb = int(40*(z-1)*2); f = scroll(bg, 330*t, 30-zb//2+int(bob), HH).copy(); s = scroll(fg, 1250*t+300, 0, 715); y0 = 1290-zb; n = min(715, HH-y0); s = s[:n]; f[y0:y0+n] = f[y0:y0+n]*(1-s[..., 3:]/255)+s[..., :3]
    w1 = wisp(t, 1500, 21, 500, 900, 900); f = f*(1-w1*.55)+np.array((236, 240, 246), np.float32)*w1*.55
    off = 640+(38+ph-640)*(1-(1-cl(t/TA))**1.9) if t < TA else 38+ph; po = off if t < TB else (38+ph)*max(0, 1-((t-TB)/(TC-TB))**2.2); fall = max(0, t-TC-.18); dy = off+fall**2*820; dx = -150*fall**2-20*fall
    q, e = bay(); k = PW/pod().shape[1]; put(f, A, X(0), Y(0), 1088*z, 1920*z)
    if po > .5 or True:
        bx, byy = X(PX-PW/2-40*k), Y(by-ph-40*k); a = q.copy() if False else q; put(f, a, bx, byy, a.shape[1]*k*z, a.shape[0]*k*z)
    fl = .85+2.2*np.exp(-hit/.28)*(t > TC)-.45*cl(hit/.6); E = np.concatenate([e[..., None]*np.array((255, 138, 40), np.float32), e[..., None]*255], -1)*min(1., fl)
    put(f, E.astype(np.float32), X(PX-PW/2-40*k), Y(by-ph-40*k), e.shape[1]*k*z, e.shape[0]*k*z)
    g = zblur(e); a = .55*fl; hh = (e.shape[0]+240)*k*z; ww = (e.shape[1]+240)*k*z; add(f, g*a, X(PX-PW/2-160*k), Y(by-ph-160*k), ww, hh, (255, 120, 30))
    roof = Y(by-ph+dy); pw = PW*z
    if roof < HH+200: drones(f, "c4", 0, X(PX+dx), roof, pw, t)
    p = podc4(); put(f, p, X(PX-PW/2), Y(by-ph+po), pw, ph*z)
    if roof < HH+200: drones(f, "c4", 1, X(PX+dx), roof, pw, t)
    if t > TC: add(f, zblur(e)*(1.5*np.exp(-hit/.20)), X(PX-PW/2-160*k), Y(by-ph-160*k), ww, hh, (255, 150, 60))
    w2 = wisp(t, 3400, 31, 1050, 1500, 520); return f*(1-w2*.34)+np.array((240, 243, 248), np.float32)*w2*.34
@functools.lru_cache(None)
def podc4():
    p = pod().copy(); _, _, _, prof = plane(); n = p.shape[0]; g = np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 60), prof[:, c]) for c in range(3)], -1)[:, None]; g = (g*.55+g.mean()*.45)*1.13; p[..., :3] = np.minimum(p[..., :3]*g, p[..., 3:]); return p.astype(np.float32)
_z = {}
def zblur(e):
    if "z" not in _z: a = np.pad(e, 120); _z["z"] = (gf(a, 14)*1.5+gf(a, 42)*1.6).astype(np.float32)
    return _z["z"]
def add(f, a, x, y, w, h, c):
    x0, y0, x1, y1 = max(0, int(x)), max(0, int(y)), min(W, int(x+w)), min(HH, int(y+h))
    if x1 <= x0 or y1 <= y0: return
    s = np.asarray(Image.fromarray(a.astype(np.float32)).resize((x1-x0, y1-y0), Image.BILINEAR, box=(max(0, (x0-x)/w*a.shape[1]), max(0, (y0-y)/h*a.shape[0]), min(a.shape[1], (x1-x)/w*a.shape[1]), min(a.shape[0], (y1-y)/h*a.shape[0])))); r = f[y0:y1, x0:x1]; r += (255-r).clip(0)/255*s[..., None]*np.array(c, np.float32)
def wisp(t, v, seed, y0, y1, gap):
    n = noise(seed, 60, 260); i = (np.arange(0, W, 2)+int(v*t)) % 4096; y = np.arange(0, HH, 2); a = np.clip((n[(y+seed*7) % 1024][:, i]-.7)/1.6, 0, 1)*np.exp(-((y[:, None]-(y0+y1)/2)/((y1-y0)/1.3))**2); return gf(a, (1.5, v/30*.12)).repeat(2, 0).repeat(2, 1)[..., None].astype(np.float32)
def frame(a):
    n, i = a; S = SUB[n]; f = sum(globals()[n](i/FPS+k/S*.5/FPS, i/FPS) for k in range(S))/S; f = gf(f, (.45, .45, 0)); lum = f.mean(-1, keepdims=True); f = lum+(f-lum)*.97
    return grain(f, 5000+i, 3.0).clip(0, 255).round().astype("uint8")
if __name__ == "__main__":
    n = sys.argv[1]
    if len(sys.argv) > 2:
        ix = [round(float(x)*FPS) for x in sys.argv[2].split(",")]
        with Pool(min(8, len(ix))) as p: fs = p.map(frame, [(n, i) for i in ix], chunksize=1)
        Image.fromarray(np.concatenate([np.asarray(Image.fromarray(x).resize((540, 960), Image.LANCZOS)) for x in fs], 1)).save(os.path.join(H, "_보기", (sys.argv[3] if len(sys.argv) > 3 else n)+".jpg"), quality=90)
    else:
        o = os.path.join(R, "영상", n+"_합성.mp4"); N = round(LEN[n]*FPS); e = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        with Pool(8) as p:
            for x in p.imap(frame, [(n, i) for i in range(N)]): e.stdin.write(x.tobytes())
        e.stdin.close(); e.wait(); print("완료", o, N)

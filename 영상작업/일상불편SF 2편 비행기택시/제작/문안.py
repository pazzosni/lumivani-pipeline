# -*- coding: utf-8 -*-
"""7컷 v2: 새 방 그림(c7case03_04)의 문 안쪽만 v1 화면에 맞춰 넣어 시작 그림과 끝 그림을 만든다.
그림/c7v2_start.png, 그림/c7v2_end.png (720x1280). 남자는 초록 배경 그림(c7green)으로 딴다."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import affine_transform, gaussian_filter as gf, binary_erosion
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(os.path.dirname(H), "그림")
rd = lambda p: np.asarray(Image.open(p).convert("RGB")).astype(np.float64)
def fit(p):
    im = Image.open(p).convert("RGB")
    if im.size != (720, 1280): w = im.height*720/1280; x = (im.width-w)/2; im = im.resize((720, 1280), Image.LANCZOS, box=(x, 0, x+w, im.height))
    return np.asarray(im).astype(np.float64)
def warp(a, M): return np.stack([affine_transform(a[..., c], M[:, :2], M[:, 2], order=1, mode="nearest") for c in range(a.shape[2])], 2)
def align(src, ref, w, n=40):
    """src를 ref에 맞추는 affine (y,x). w=맞출 때 보는 곳"""
    M = np.array([[1., 0, 0], [0, 1, 0]]); yy, xx = np.mgrid[0:1280, 0:720]
    for sg in (12, 5, 2):
        f = lambda a: gf(a.mean(2), sg)-gf(a.mean(2), sg*6)
        s, r = f(src), f(ref); r = r/r[w > .5].std(); s = s/s[w > .5].std(); gy, gx = np.gradient(s); st = 2
        for _ in range(n):
            t = [affine_transform(v, M[:, :2], M[:, 2], order=1, mode="nearest")[::st, ::st] for v in (s, gy, gx)]; Y, X = yy[::st, ::st], xx[::st, ::st]; e = r[::st, ::st]-t[0]
            W = w[::st, ::st]/(1+(e/.6)**2); J = np.stack([t[1]*Y, t[1]*X, t[1], t[2]*Y, t[2]*X, t[2]], -1).reshape(-1, 6); sc = np.array([1e3, 1e3, 1, 1e3, 1e3, 1]); J = J/sc
            d = np.linalg.solve(J.T@(J*W.reshape(-1, 1))+1e-3*np.eye(6), J.T@(W*e).ravel())/sc; M = M+d.reshape(2, 3)
            if np.abs(d*sc).max() < 1e-3: break
    return M
def poly(pts, blur=.8):
    im = Image.new("L", (2880, 5120)); ImageDraw.Draw(im).polygon([(4*x, 4*y) for x, y in pts], fill=255); return np.asarray(im.resize((720, 1280), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))).astype(float)/255
# 문 안쪽 (사람 없는 프레임을 2배로 키워 본 좌표, 원점 80,60)
P = [(162,168),(250,214),(300,264),(380,334),(460,404),(506,444),(511,490),(513,760),(510,1000),(501,1200),(492,1400),(478,1666),(91,1768),(106,1700),(126,1560),(151,1330),(166,1080),(181,830),(189,680),(191,480),(181,300)]
P = [(80+x/2, 60+y/2) for x, y in P]
E = fit(os.path.join(os.path.dirname(H), "재료", "c7빈문.png")); S = fit(os.path.join(G, "sfday2_c7_pick.png")); N = fit(os.path.join(G, "c7case03_04.png")); K = fit(os.path.join(G, "c7green_02.png"))
door = poly(P); body = poly([(60, 0), (330, 0), (560, 330), (560, 800), (395, 800), (395, 300), (330, 890), (60, 940)], 3)
body = poly([(0, 0), (120, 0), (355, 270), (355, 895), (70, 960), (0, 960)], 3)*(1-gf((door > .02).astype(float), 3).clip(0, .5)*2)
if __name__ == "__main__":
    Mn = align(N, E, body); room = warp(N, Mn); print("방→빈문\n", Mn.round(4)); 
    top = poly([(0, 0), (120, 0), (355, 270), (355, 440), (0, 440)], 3)+poly([(0, 440), (150, 440), (130, 960), (0, 960)], 3); Ms = align(E, S, np.clip(top, 0, 1)*body); print("빈문→시작\n", Ms.round(4))
    # 5컷 벽 색(차분한 흰 크림)에 가깝게. 주황 캐리어는 그대로
    sat = room.max(2)-room.min(2); keep = gf(np.clip((sat-95)/40, 0, 1), 1)[..., None]; g = room*np.array([.985, 1.01, 1.10]); room = np.clip(room*keep+g*(1-keep), 0, 255)
    d = door[..., None]; end = E*(1-d)+room*d
    # 캐리어의 동그란 배지 지우기 (빈문 좌표)
    by, bx = 795, 273; yy, xx = np.mgrid[0:1280, 0:720]; q = np.hypot(yy-by, xx-bx); b = np.clip((13-q)/3, 0, 1)[..., None]; ring = room[(q > 14) & (q < 19)]; room = room*(1-b)+np.median(ring, 0)*b
    big = warp(np.concatenate([room, d], 2), Ms); r2, d2 = big[..., :3], big[..., 3:]
    mg = np.clip((K[..., 1]-np.maximum(K[..., 0], K[..., 2])-12)/40, 0, 1); man = gf((mg < .5).astype(float), 4); Mk = align(K, S, (man > .05).astype(float)); K2 = warp(np.concatenate([K, (1-mg)[..., None]], 2), Mk); print("초록→시작\n", Mk.round(4))
    a = np.clip((gf(K2[..., 3], .8)-.55)/.4, 0, 1); kc = K2[..., :3].copy(); kc[..., 1] = np.minimum(kc[..., 1], np.maximum(kc[..., 0], kc[..., 2])); core = gf(binary_erosion(a > .95, iterations=3).astype(float), 1)[..., None]
    man_c = S*core+kc*(1-core); a = a[..., None]
    # 앉은 자리와 등 뒤의 옅은 그림자
    sh = gf(np.roll(a[..., 0], (10, -8), (0, 1)), 14)*.38*np.clip((np.arange(1280)-560)/250, 0, 1)[:, None]; r2 = r2*(1-sh[..., None])
    start = S*(1-d2)+(r2*(1-a)+man_c*a)*d2
    # 끝 그림: 시작 그림에서 남자와 그림자 자리만 빈 장면으로 바꿔 카메라가 그대로 있게 한다
    E2 = warp(fit(os.path.join(H, "_작업", "c7v2", "o_065.png")), Ms); m0 = (K2[..., 3] > .1).astype(float); m0[960:1240, 120:470] = 1
    hole = np.clip(gf((gf(m0, 6) > .02).astype(float), 10)*1.9, 0, 1)*np.clip((1246-np.arange(1280))/20, 0, 1)[:, None]
    ok = ((gf(K2[..., 3], 8) < .01) & (S.mean(2) > 170) & (E2.mean(2) > 170)).astype(float); ok[:890] = 0      # 모래 밝기와 색 맞추기
    bl = lambda v: np.stack([gf(v[..., c]*ok, 45) for c in range(3)], 2); gm = np.clip(bl(S)/np.maximum(bl(E2), 1e-3), .8, 1.2); gm = 1+(gm-1)*np.clip((np.arange(1280)-900)/60, 0, 1)[:, None, None]
    h3 = hole[..., None]; end = S*(1-h3)+E2*gm*h3; end = end*(1-d2)+big[..., :3]*d2
    for n, v in (("start", start), ("end", end)): Image.fromarray(np.clip(v, 0, 255).round().astype(np.uint8)).save(os.path.join(G, "c7v2_%s.png" % n))

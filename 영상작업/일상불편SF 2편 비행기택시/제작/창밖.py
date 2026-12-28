# -*- coding: utf-8 -*-
"""5컷 창밖: 사람 클립은 그대로 두고 둥근 창 안쪽만 빠르게 지나가는 구름 층으로 바꾼다.
창밖.py 클립프레임폴더 먼그림 가까운그림 [미리보기 번호,…]  -> 영상/c5_합성.mp4 또는 _보기/c5p.jpg"""
import sys, os, glob, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter1d as gf1, uniform_filter1d as uf1, binary_dilation, gaussian_filter
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); X0, Y0, W, HH = 520, 100, 560, 1100
D, FAR, NEAR = sys.argv[1:4]; FH = int(os.environ.get("FH", 544)); F = sorted(glob.glob(os.path.join(D, "*.png"))); rng = np.random.default_rng(5)
rd = lambda p: np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
# 45번째 프레임에서 본 유리 테두리(잘라낸 좌표). 오른쪽은 화면 밖으로 나간다
P = [(76,500),(82,400),(105,300),(150,192),(215,116),(300,66),(390,51),(455,61),(515,96),(562,165),(564,852),(504,934),(437,980),(368,997),(284,975),(201,914),(140,832),(101,741),(80,620)]
def curve(p):
    q = np.array(p, float); L = q[:10]; B = q[10:]; from scipy.interpolate import splprep, splev
    s = np.r_[B, L]; tck, _ = splprep(s.T, s=20, k=3); return np.array(splev(np.linspace(0, 1, 400), tck)).T
C = curve(P)
def edge(f):
    c = f[Y0:Y0+HH, X0:]; b = (c[..., 2]-c[..., 0]) > 55
    return np.median([np.argmax(b[y, 30:])+30 for y in range(330, 480, 6)]), np.median([np.argmax(b[20:, x])+20 for x in range(340, 440, 6)])
fr = [rd(p) for p in F]; E = np.array([edge(f) for f in fr]); E = np.stack([gf1(E[:, 0], 2), gf1(E[:, 1], 2)], 1); print("창 흔들림 px", E[::12].round(1).tolist()); E -= E[min(44, len(E)-1)]
far = 255*np.clip(rd(FAR)/255*1.08, 0, 1)**.85; near = 255*np.clip(rd(NEAR)/255*1.12, 0, 1)**.72; hz = 545
def mask(i):
    im = Image.new("L", (W*3, HH*3)); ImageDraw.Draw(im).polygon([(3*(x+E[i, 0]), 3*(y+E[i, 1])) for x, y in C], fill=255)
    return np.asarray(im.resize((W, HH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.9))).astype(np.float32)/255
def roll(img, x, w):   # 줄마다 다른 양(x)만큼 옆으로 민다
    xs = (x[:, None]+np.arange(w)[None]) % (img.shape[1]-1); a = xs.astype(int); t = (xs-a)[..., None]; r = np.arange(img.shape[0])[:, None]; return img[r, a]*(1-t)+img[r, a+1]*t
mir = lambda im: np.concatenate([im, im[:, ::-1]], 1)
far = mir(far); near = mir(near)
fh = FH; ys = np.arange(HH)-hz; FR = far[np.clip(fh+ys, 0, far.shape[0]-1)]; vfar = 60+np.clip(ys, 0, 460)/460*190
wh = np.clip((near[..., 0]/np.maximum(near[..., 2], 1)-.80)/.14, 0, 1); wh = np.clip(wh*1.05, 0, 1); near = near/255
def frame(i, t):
    x = 200+vfar*t; far_ = sum(roll(FR, x+vfar*s/30, W) for s in (0, .25, .5))/3
    top = 735; o = far_; V = 620; ah = near.shape[0]; ns_ = 330
    sel = np.arange(HH-top)+NY; sel = np.clip(sel, 0, ah-1)
    acc = 0; am = 0
    for s in np.linspace(0, .5, 6): xx = np.full(len(sel), 100+V*(t+s/30)); a = roll(wh[sel][..., None], xx, W); acc = acc+roll(near[sel], xx, W)*a; am = am+a
    acc, am = acc/6, am/6; o = o.copy(); o[top:] = o[top:]*(1-am)+acc*255
    return o
rows = np.where(wh.mean(1) > .02)[0]; NY = max(0, rows[0]-5)
def comp(i, t):
    f = fr[i].copy(); c = f[Y0:Y0+HH, X0:]; m = mask(i)
    k = (c[..., 0]-c[..., 2]) > 22; k &= np.arange(HH)[:, None] > 700
    if k[:, 90:].any() and i < 16: fg = gaussian_filter(binary_dilation(k, iterations=5).astype(np.float32), 1.5); g = np.zeros_like(fg); g[820:960, 90:180] = 0; m = m*(1-fg)
    g = frame(i, t); g = 255*(g/255)**.95; g += rng.normal(0, 2.0, g.shape[:2])[..., None]
    c[:] = c*(1-m[..., None])+g*m[..., None]; return np.clip(f, 0, 255).astype(np.uint8)
if len(sys.argv) > 4:
    n = [int(v) for v in sys.argv[4].split(",")]; Image.fromarray(np.concatenate([comp(i, i/30)[::2, ::2] for i in n], 1)).save(os.path.join(H, "_보기", "c5p.jpg"), quality=92)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", os.path.join(R, "영상", "c5_합성.mp4")], stdin=subprocess.PIPE)
    for i in range(len(fr)): p.stdin.write(comp(i, i/30).tobytes())
    p.stdin.close(); p.wait(); print("완료")

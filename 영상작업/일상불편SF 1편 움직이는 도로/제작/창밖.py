# -*- coding: utf-8 -*-
"""c6 창밖을 빠르게 (그래픽카드 안 씀). python 창밖.py [프레임,.. 저장폴더]  → 영상\\c6_합성v2.mp4 (90프레임, 30fps)
사람은 v1 클립(재료\\v2\\c6\\001~090.png: c6_mix_01 을 30fps 로 부드럽게 늘린 것) 그대로. 원래 창밖(먼 건물)은 가장 느린 층으로 두고, 그 앞에 중간 층과 가까운 가로수·건물 층을 오른쪽→왼쪽으로 지나가게 한다."""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as gf, gaussian_filter1d as g1
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); R = os.path.dirname(H); M = os.path.join(R, "재료", "v2"); W, HH = 1080, 1920
VN, VM = 1000., 330.      # 가까운 층, 중간 층 속도 (픽셀/초). 창 폭 약 530 → 가까운 것은 0.5~0.8초에 지나간다
# (그림, 화면에서의 높이 px, 왼쪽 끝 위치 px(0초), 바닥 y)
NEAR = [("out_tree1_01", 620, 760, 800), ("post", 0, 1330, 0), ("out_tree3_01", 560, 1560, 790), ("out_bld1_01", 400, 2130, 790), ("post", 0, 2960, 0), ("out_tree1_02", 640, 3160, 800), ("out_tree2_01", 560, 3830, 790), ("post", 0, 4540, 0)]
T_ = ["out_tree1_01", "out_tree2_01", "out_tree1_02", "out_tree3_01"]
MID = [("out_bld2_01", 250, 380, 775), ("out_bld1_01", 210, 1330, 775)]+[(T_[i*7 % 4], 215+(i*53) % 70, -200+i*105+(i*37) % 40, 835+(i*29) % 25) for i in range(24)]      # 낮은 나무들이 이어진 줄 + 건물
Y0, Y1 = 330, 800
def cut(n, h):
    """흰 배경에서 오려 낸 (미리 곱한 RGB, 알파), 높이 h"""
    a = np.asarray(Image.open(os.path.join(M, n+".png")).convert("RGB")).astype(np.float32); lo = a.min(-1); bg = np.median(lo[:30]); al = np.clip((bg-10-lo)/60, 0, 1)
    if "bld" in n:      # 건물 안의 밝은 창은 배경이 아니다: 위에서 내려오는 하늘만 지운다
        al = np.clip(np.maximum.accumulate(gf(al, 1.5), 0)*1.6-.2, 0, 1); al[:, :1] = 0
    ys, xs = np.where(al > .5); b = ys.min(), ys.max()+1, xs.min(), xs.max()+1; a, al = a[b[0]:b[1], b[2]:b[3]], al[b[0]:b[1], b[2]:b[3]]; w = max(2, round(a.shape[1]*h/a.shape[0]))
    x = np.concatenate([a*al[..., None], al[..., None]*255], -1); return np.stack([np.asarray(Image.fromarray(x[..., c]).resize((w, h), Image.BOX if h < a.shape[0]/2 else Image.LANCZOS)) for c in range(4)], -1)
def strip(L, tone, lift, blur, soft):
    """층 전체를 긴 띠 하나로 그린 뒤 가로로 흐린다 (셔터가 열린 동안 지나간 거리)"""
    n = 5400; o = np.zeros((Y1-Y0, n, 4), np.float32); off = 1400
    for nm, h, x, by in L:
        if nm == "post":
            s = np.zeros((Y1-Y0, 17, 4), np.float32); s[..., :3] = (34, 26, 22); s[..., 3] = 255; y = by-h
            x0, y0, s = x+off, 0, s
        else: s = cut(nm, h); x0, y0 = x+off, by-h-Y0
        a0, a1 = max(0, -y0), min(s.shape[0], o.shape[0]-y0); s = s[a0:a1]; y0 = max(0, y0); w = min(s.shape[1], n-x0); s = s[:, :w]; r = o[y0:y0+s.shape[0], x0:x0+w]; r *= 1-s[..., 3:]/255; r += s
    c = o[..., :3]*np.array(tone, np.float32)+np.array(lift, np.float32)*o[..., 3:]/255; o = np.concatenate([c, o[..., 3:]], -1); o = gf(o, (soft, 0, 0)); k = max(1, int(blur)); p = np.cumsum(np.pad(o.astype(np.float64), ((0, 0), (k, 0), (0, 0))), 1); o[:, k-1:] = ((p[:, k:]-p[:, :-k])/k)[:, k-1:]
    return g1(o, k*.12+soft*.6, axis=1).astype(np.float32), off
def shift(s, off, x):
    """화면 왼쪽 끝이 띠의 off+x 에 오게 (소수점까지)"""
    q = off+x; i = int(np.floor(q)); f = q-i; i = np.clip(i, 0, s.shape[1]-W-2); return s[:, i:i+W]*(1-f)+s[:, i+1:i+W+1]*f
# 컵·손의 윗선 (3프레임마다, (500,600) 기준 px). 울타리 위로 올라온 부분만 필요
CUP = {22: [(60, 128), (165, 126), (178, 142)], 25: [(60, 125), (100, 118), (140, 122), (147, 142), (160, 153)], 28: [(60, 122), (100, 113), (128, 122), (140, 142), (150, 148)], 31: [(50, 118), (85, 108), (118, 124), (125, 140), (140, 143), (155, 160)], 34: [(40, 112), (80, 100), (108, 116), (118, 134), (138, 130), (152, 145), (160, 160)], 37: [(40, 105), (80, 90), (106, 106), (115, 112), (138, 114), (150, 136), (168, 142), (180, 160)],
 40: [(40, 88), (75, 73), (102, 86), (112, 98), (132, 96), (148, 108), (170, 118), (190, 132), (205, 150)], 43: [(35, 80), (65, 62), (98, 76), (108, 84), (130, 80), (152, 92), (185, 108), (212, 128), (228, 150)], 46: [(35, 68), (70, 52), (102, 62), (122, 64), (150, 75), (178, 90), (208, 108), (228, 130), (236, 160)], 49: [(35, 52), (70, 40), (98, 50), (118, 48), (142, 56), (168, 66), (198, 77), (220, 95), (233, 115), (238, 160)],
 52: [(30, 48), (65, 33), (90, 42), (114, 42), (142, 50), (172, 63), (203, 78), (224, 92), (235, 115), (240, 160)], 55: [(30, 40), (60, 26), (90, 35), (113, 34), (142, 42), (172, 57), (203, 73), (224, 90), (235, 115), (238, 160)], 61: [(30, 42), (60, 27), (92, 36), (115, 36), (145, 45), (175, 60), (205, 75), (224, 92), (235, 118), (238, 160)], 64: [(25, 48), (55, 35), (92, 45), (118, 47), (152, 59), (183, 73), (213, 88), (230, 105), (237, 160)],
 67: [(25, 52), (55, 39), (92, 52), (113, 57), (147, 69), (178, 85), (207, 103), (225, 122), (233, 160)], 70: [(30, 60), (65, 47), (102, 60), (122, 69), (153, 82), (178, 97), (203, 116), (224, 140), (232, 165)], 73: [(40, 70), (85, 57), (125, 67), (133, 85), (152, 89), (178, 103), (198, 117), (218, 140), (228, 165)], 76: [(50, 82), (120, 69), (147, 82), (158, 108), (178, 109), (198, 125), (208, 145)], 79: [(60, 102), (120, 92), (152, 89), (177, 106), (182, 138), (196, 142)], 82: [(70, 128), (165, 116), (188, 132), (192, 150)], 85: [(80, 172), (200, 170)]}
def cup(i):
    """i(1~90)번 프레임의 컵·손 가림막"""
    ks = sorted(CUP); m = Image.new("L", (W, HH)); 
    if i < 20 or i > 85: return np.zeros((HH, W), np.float32)
    a = max([k for k in ks if k <= i] or [ks[0]]); b = min([k for k in ks if k >= i] or [ks[-1]]); u = 0 if a == b else (i-a)/(b-a); xs = np.linspace(20, 260, 121)
    f = lambda k: np.interp(xs, *zip(*CUP[k]), right=CUP[k][-1][1]+1)+np.maximum(0, xs-CUP[k][-1][0])*3; y = f(a)*(1-u)+f(b)*u-2+(22-i)*12*(i < 22)
    ImageDraw.Draw(m).polygon([(500+x, 600+v) for x, v in zip(xs, y)]+[(760, 1000), (520, 1000)], fill=255); return gf(np.asarray(m).astype(np.float32)/255, 1.8)
G = {}
def setup():
    if G: return
    yy, xx = np.mgrid[0:HH, 0:W].astype(np.float32); m = Image.new("L", (W*2, HH*2)); z = lambda p: [((x*.75)*2, (y*.75+330)*2) for x, y in p]
    ImageDraw.Draw(m).polygon(z([(731, 100), (738, 74), (756, 62), (900, 62), (1050, 70), (1200, 86), (1320, 107), (1445, 142), (1445, 700), (850, 660), (829, 548), (795, 390), (760, 245)]), fill=255); f = np.asarray(m.resize((W, HH), Image.BOX)).astype(np.float32)/255
    rail = 737+(xx-640)*.036; f = f*np.clip((rail-yy)/3+.5, 0, 1); G["front"] = gf(f, .7); m = Image.new("L", (W, HH)); ImageDraw.Draw(m).polygon([(0, 398), (150, 392), (285, 389), (322, 402), (342, 436), (352, 520), (300, 720), (200, 726), (0, 726)], fill=255); G["rear"] = gf(np.asarray(m).astype(np.float32)/255, 1.2)
    G["near"] = strip(NEAR, (.86, .70, .58), (18, 10, 5), VN/30*.8, 1.8); G["mid"] = strip(MID, (.60, .54, .46), (98, 62, 38), VM/30*.8, 3.4)
    G["face"] = np.exp(-(((xx-560)/300)**2+((yy-690)/300)**2)**1.5)
def comp(i, far=None):
    setup(); f = np.asarray(Image.open(os.path.join(M, "c6", "%03d.png" % i)).convert("RGB")).astype(np.float32); t = (i-1)/30; o = f.copy(); s = f[Y0:Y1]; lum = s.mean(-1); c = cup(i)[Y0:Y1]
    a = G["front"][Y0:Y1]*(1-c); b = G["rear"][Y0:Y1]*np.clip((lum-95)/65, 0, 1); m = (a+b).clip(0, 1)[..., None]; g = s
    for k, v in (("mid", VM), ("near", VN)): l = shift(*G[k], v*t); g = g*(1-l[..., 3:]/255)+l[..., :3]
    o[Y0:Y1] = s*(1-m)+g*m; w = G["near"][0]
    occ = lambda u: float(shift(*G["near"], VN*u)[60:400, 640:1070, 3].mean()/255); d = np.mean([occ(max(0, t+e)) for e in (-.05, 0, .05)]); inside = 1-np.maximum(G["front"], G["rear"]*np.pad(np.clip((lum-95)/65, 0, 1), ((Y0, HH-Y1), (0, 0)))); inside = np.maximum(inside, cup(i))      # 해를 가리면 얼굴·컵이 살짝 어두워진다
    return o*(1+inside*(.05-.24*d)*(.35+.65*G["face"]))[..., None]
def frame(i): r = np.random.default_rng(900+i); n = gf(r.normal(0, 1, (HH//2, W//2)), .6).repeat(2, 0).repeat(2, 1); return (comp(i)+n[..., None]*2.0).clip(0, 255).round().astype("uint8")
if __name__ == "__main__":
    if len(sys.argv) > 1:
        ix = [int(x) for x in sys.argv[1].split(",")]
        with Pool(min(8, len(ix))) as p: fs = p.map(frame, ix, chunksize=1)
        for i, x in zip(ix, fs): Image.fromarray(x).save(os.path.join(sys.argv[2], "c6_%03d.png" % i))
        n = 4; r = -(-len(fs)//n); o = Image.new("RGB", (540*n, 480*r))
        for j, x in enumerate(fs): o.paste(Image.fromarray(x).crop((0, 300, 1080, 1260)).resize((540, 480), Image.LANCZOS), (j % n*540, j//n*480))
        o.save(os.path.join(sys.argv[2], "_c6.jpg"), quality=90)
    else:
        o = os.path.join(R, "영상", "c6_합성v2.mp4"); e = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        with Pool(8) as p:
            for x in p.imap(frame, range(1, 91)): e.stdin.write(x.tobytes())
        e.stdin.close(); e.wait(); print("완료", o)

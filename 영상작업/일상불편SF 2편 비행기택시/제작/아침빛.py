# -*- coding: utf-8 -*-
"""2컷 v2: 문에서 나온 진한 노을빛을 3컷 아침빛에 가깝게 낮추고, 끝부분 바닥의 분홍 얼룩을 지운다.
_작업/c2v2/o_*.png -> 영상/c2_아침빛.mp4 (16fps). 번호를 주면 _보기/c2v2.jpg 미리보기"""
import os, sys, glob, subprocess, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as gf
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "_작업", "c2v2")
rd = lambda p: np.asarray(Image.open(p).convert("RGB")).astype(np.float64)
F = sorted(glob.glob(os.path.join(D, "o_*.png"))); REF = rd(os.path.join(D, "ref.png")); yy, xx = np.mgrid[0:1280, 0:720]
f0 = rd(F[0]); q = np.linspace(2, 98, 25)
top = [np.percentile(f0[:560, :, c], q) for c in range(3)]; rt = [np.percentile(REF[:560, :, c], q) for c in range(3)]
low = np.median(f0[1190:1270], (0, 1)); rl = np.median(REF[1190:1270], (0, 1)); print("길 색", low.round(), "→ 3컷", rl.round())
print("위쪽 중간값", [round(float(np.median(f0[:560, :, c]))) for c in range(3)], [round(float(np.median(REF[:560, :, c]))) for c in range(3)])
wy = np.clip((yy-560)/160, 0, 1)[..., None]; floor = np.clip((yy-893)/16, 0, 1)
B = [(37, 403, 1082), (39, 411, 1070), (41, 421, 1056), (43, 427, 1045), (45, 432, 1027), (47, 435, 1016), (49, 436, 1008)]
Q = [(1, (35,962,110,968,108,1062,31,1058)), (6, (66,944,136,968,98,1078,20,1060)), (11, (84,944,171,979,127,1092,38,1066)), (15, (146,940,227,975,180,1085,96,1058)), (19, (208,933,281,958,246,1066,165,1043)), (23, (259,921,328,938,289,1048,213,1023)), (27, (290,905,367,918,346,1020,262,1000)),
     (31, (330,892,398,900,376,1002,306,986)), (35, (356,877,421,884,405,983,340,968)), (39, (376,866,438,873,424,965,361,953)), (43, (386,855,446,860,437,947,379,939)), (49, (389,848,446,852,444,927,387,915))]
def one(i):
    a = rd(F[i-1]); rb = a[..., 0]-a[..., 2]
    # 캐리어는 그대로 둔다: 눈으로 표시한 네 귀퉁이를 프레임 사이에서 이어 쓴다
    k = [np.interp(i, [q[0] for q in Q], [q[1][j] for q in Q]) for j in range(8)]; im = Image.new("L", (2880, 5120)); ImageDraw.Draw(im).polygon([(4*k[j], 4*k[j+1]) for j in (0, 2, 4, 6)], fill=255, outline=255, width=8)
    case = gf(np.asarray(im.resize((720, 1280), Image.LANCZOS)).astype(float)/255, 1.3)
    # 1) 바닥에 깔린 주황빛
    w = np.clip(gf(np.clip(rb+8, 0, 150), .8), 0, None)*floor*(1-case); L = a.mean(2); L2 = L-.30*w; tint = low/low.mean()
    o = a*(1-0); neu = L2[..., None]*tint*np.array([1.05, 1.0, .95]); k = (np.clip(w/30, 0, 1)*.82)[..., None]; o = o*(1-k)+neu*k
    # 2) 문 안의 진한 노랑을 크림색으로
    ins = gf(((yy > 655) & (yy < 893) & (xx > 270) & (xx < 535)).astype(float), 3)*(1-case)*np.clip((rb-45)/50, 0, 1)*np.clip((a[..., 1]-a[..., 2]-18)/25, 0, 1)
    m = a.max(2, keepdims=True); cream = m*np.array([1, .945, .845]); o = o*(1-.62*ins[..., None])+cream*(.62*ins[..., None])
    # 3) 전체를 3컷 색에 가깝게
    g2 = o*(1+(rl/low-1)*np.clip(1-(o.max(2)-90)/110, 0, 1)[..., None]); o = o+.75*(g2-o)*wy; o = o*(1+(1-wy)*(np.array([1.0, 1.02, 1.035])-1))
    # 4) 분홍 얼룩: 낮은 주파수만 둘레 값으로 메우고 바닥 결은 남긴다
    if i >= 35:
        bx, by = [np.interp(i, [b[0] for b in B], [b[j] for b in B]) for j in (1, 2)]; s = min(1, (i-34)/2); r = np.hypot((xx-bx)/30, (yy-by)/34); m = np.clip((1.25-r)/.3, 0, 1); lo = gf(o, (3, 3, 0)); hi = o-lo; v = lo.copy(); hole = m > 0; v[hole] = np.median(lo[(r > 1.25) & (r < 1.45)], 0)
        y0, y1, x0, x1 = int(by-60), int(by+60), int(bx-60), int(bx+60); u = v[y0:y1, x0:x1]; h = hole[y0:y1, x0:x1]
        for _ in range(600): u[h] = (.25*(np.roll(u, 1, 0)+np.roll(u, -1, 0)+np.roll(u, 1, 1)+np.roll(u, -1, 1)))[h]
        mm = (m*s)[..., None]; o = o*(1-mm)+(v+hi)*mm
    return np.clip(o, 0, 255).round().astype(np.uint8)
if len(sys.argv) > 1:
    n = [int(v) for v in sys.argv[1].split(",")]; Image.fromarray(np.concatenate([np.concatenate([rd(F[i-1]).astype(np.uint8), one(i)], 0) for i in n]+[np.concatenate([REF.astype(np.uint8)]*2, 0)], 1)[::2, ::2]).save(os.path.join(H, "_보기", "c2v2.jpg"), quality=93)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "720x1280", "-r", "16", "-i", "-", "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", os.path.join(os.path.dirname(H), "영상", "c2_아침빛.mp4")], stdin=subprocess.PIPE)
    for i in range(1, len(F)+1): p.stdin.write(one(i).tobytes())
    p.stdin.close(); p.wait(); print("완료")

# -*- coding: utf-8 -*-
"""1228-01 실사판 조립. run.py build.py clips(앵커 30fps) | sheet 이름 t,.. 칸 너비 | make | sound
모든 클립은 프레임을 차례로 한 장씩 쓴다(배속·되감기 없음)."""
import os, sys, json, subprocess, time
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); from mixer import *
B = os.path.join(H_, "_build"); ROOT = os.path.dirname(H_); W, H, FPS = 1080, 1920, 30
T = json.load(open(os.path.join(H_, "timeline.json"), encoding="utf-8")); LN = T["lines"]; TOTAL = T["total"]; NF = round(TOTAL * FPS); c = lambda l, k, e=1: LN[l]["caps"][k][e]
J = json.load(open(os.path.join(H_, "shots.json"), encoding="utf-8")); SV = json.load(open(os.path.join(H_, "s2v.json")))
# (이름, 시작초). 끝 = 다음 컷 시작
CUT = [("h1", 0), ("h2", 1.0), ("a1", 2.2), ("w1", 5.0), ("c1", 7.25), ("c2", 8.7), ("c3", 9.6333), ("a2", 10.6333), ("s1", 15.3333), ("s2", 17.3333), ("t1", 18.4), ("t2", 20.7333), ("t3", 23.1), ("a3", 25.7667), ("e1", 27.5), ("e2", 30.0667), ("e3", 32.0), ("a4", 33.4)]
F0 = [round(a * FPS) for _, a in CUT] + [NF]; RED, YEL, INK, WHITE, MINT = (214, 20, 30), (255, 214, 40), (14, 18, 30), (255, 255, 255), (22, 160, 120)
ease = lambda x: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., x)))
def pop(t, t0, d=.3):
    u = (t - t0) / d; return 0 if u <= 0 else 1 if u >= 1 else 1 - 2 ** (-9 * u) * np.cos(u * np.pi * 2.1)
@lru_cache(None)
def font(s): return ImageFont.truetype(r"H:\LUMIVANI\영상작업\fonts\Inter-ExtraBold.otf", int(s))
def src(n):                                                              # (파일, 시작 프레임)
    s = J[n]; i = [x for x, _ in CUT].index(n); need = F0[i + 1] - F0[i]
    return os.path.join(B, f"k_{n}.mp4"), 0, need
@lru_cache(4)
def frames(n):
    p, at, need = src(n)
    if not os.path.exists(p): return [np.full((1280, 720, 3), 70, np.uint8)] * need
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; a = np.frombuffer(r, np.uint8).reshape(-1, 1280, 720, 3); assert len(a) >= at + need, (n, len(a), at, need); return a[at:at + need]
def fit(s, mx, z):
    while font(z).getlength(s) > mx: z -= 2
    return z
def ct(d, x, y, s, z, col=WHITE, an="mm", **k): d.text((x, y), s, col, font(z), an, **k)
def layer(w, h): im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def put(im, l, cx, cy, s=1.):
    if s <= .02: return
    if abs(s - 1) > .004: l = l.resize((max(1, int(l.width * s)), max(1, int(l.height * s))), Image.BICUBIC)
    im.paste(l, (int(cx - l.width / 2), int(cy - l.height / 2)), l)
@lru_cache(None)
def nf(z, w="Bold SemiCondensed"):                                       # 방송 자막용 좁은 고딕
    f = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", int(z)); f.set_variation_by_name(w); return f
def nfit(s, mx, z):
    while nf(z).getlength(s) > mx: z -= 1
    return z
NAVY, TX = (10, 26, 58), 926                                             # TX = 글자 오른쪽 끝 (플랫폼 버튼 자리 비움)
Y0, Y1, Y2, Y3, Y4 = 1222, 1284, 1392, 1498, 1548                        # 꼬리표 / 제목 띠 / 말 자막 띠 / 흐르는 줄 / 끝
TICK = ["YAZIO: PASSWORDS AND FULL CARD NUMBERS WERE NOT ACCESSED", "YAZIO: NO SIGNS THE DATA WAS PUBLISHED OR MISUSED", "YAZIO FOUND THE BREACH ON NOV 18", "YAZIO SAYS IT NEVER ASKS FOR PASSWORDS OR PAYMENT DETAILS BY EMAIL"]
@lru_cache(None)
def tickl():
    f = nf(34, "SemiBold SemiCondensed"); w = sum(int(f.getlength(x)) + 90 for x in TICK); l = Image.new("RGB", (w, Y4 - Y3), (238, 241, 246)); d = ImageDraw.Draw(l); x = 0
    for q in TICK: d.text((x, 26), q, INK, f, "lm"); x += int(f.getlength(q)) + 90; d.rectangle([x - 52, 18, x - 38, 32], RED)
    return l
@lru_cache(None)
def corner():                                                            # 왼쪽 위 고정 표시
    l, d = layer(620, 92); d.rectangle([0, 0, 306, 47], (0, 0, 0, 205)); d.text((16, 25), "AI DRAMATIZATION", WHITE, nf(36), "lm"); f = nf(27, "SemiBold SemiCondensed"); q = "SOURCES: YAZIO, MALWAREBYTES"; d.rectangle([0, 48, int(f.getlength(q)) + 32, 91], (0, 0, 0, 165)); d.text((16, 71), q, WHITE, f, "lm"); return l
@lru_cache(None)
def headl(n, q):
    l = Image.new("RGB", (W, Y2 - Y1), WHITE); d = ImageDraw.Draw(l); x = 48
    if n: d.rectangle([0, 0, 118, Y2 - Y1], RED); d.text((62, 56), n, WHITE, nf(92), "mm"); x = 146
    d.text((x, 56), q, INK, nf(nfit(q, TX - x, 82)), "lm"); return l
def lower(im, i, t, h, th, q):
    d = ImageDraw.Draw(im); d.rectangle([0, Y0, 436, Y1], RED); d.polygon([(48, Y0 + 47), (72, Y0 + 12), (96, Y0 + 47)], WHITE); d.rectangle([70, Y0 + 24, 74, Y0 + 36], RED); d.rectangle([70, Y0 + 39, 74, Y0 + 43], RED); d.text((114, Y0 + 32), "SECURITY ALERT", WHITE, nf(46), "lm")
    d.rectangle([0, Y1, W, Y2], WHITE); l = headl(*h); u = ease((t - th) / .2); w = max(1, int(W * u)); im.paste(l.crop((0, 0, w, l.height)), (0, Y1))
    d.rectangle([0, Y2, W, Y3], NAVY); d.rectangle([0, Y2, 14, Y3], RED)
    if q:
        P = [(p, j % 2) for j, p in enumerate(q.split("*")) if p]; f = nf(nfit(q.replace("*", ""), TX - 48, 80)); x = 48
        for p, y in P: d.text((x, Y2 + 55), p, YEL if y else WHITE, f, "lm"); x += f.getlength(p)
    l = tickl(); x = 260 - (i * 4) % l.width
    while x < W: im.paste(l, (x, Y3)); x += l.width
    d.rectangle([0, Y3, 214, Y4], RED); d.text((107, Y3 + 26), "MUST KNOW", WHITE, nf(36), "mm")
@lru_cache(None)
def big():
    l, d = layer(900, 300); d.rectangle([0, 0, 899, 205], RED); d.text((450, 108), "26.5 MILLION", WHITE, nf(nfit("26.5 MILLION", 820, 200)), "mm"); d.rectangle([0, 206, 899, 299], WHITE); d.text((450, 254), "USERS AFFECTED WORLDWIDE", INK, nf(66), "mm"); return l
def tick(d, x, y, r, ok=True):
    d.ellipse([x - r, y - r, x + r, y + r], MINT if ok else RED); k = r * .42
    if ok: d.line([(x - k, y), (x - k * .2, y + k * .8), (x + k * 1.1, y - k * .8)], WHITE, int(r * .26), "curve")
    else: d.line([(x - k, y - k), (x + k, y + k)], WHITE, int(r * .28)); d.line([(x + k, y - k), (x - k, y + k)], WHITE, int(r * .28))
@lru_cache(None)
def row(s, ok=1, w=780):
    l, d = layer(w, 104); d.rectangle([0, 0, w - 1, 103], WHITE); d.rectangle([0, 0, 103, 103], MINT if ok else RED); k = 24
    d.line([(52 - k, 54), (45, 74), (52 + k, 32)] if ok else [(52 - k, 52 - k), (52 + k, 52 + k)], WHITE, 13, "curve")
    if not ok: d.line([(52 + k, 52 - k), (52 - k, 52 + k)], WHITE, 13)
    d.text((130, 54), s, INK, nf(nfit(s, w - 160, 68)), "lm"); return l
@lru_cache(None)
def billc(x):                                                            # 가짜 청구 알림 (상표 없음)
    l, d = layer(660, 300); d.rectangle([0, 30, 599, 299], WHITE); d.rectangle([0, 30, 599, 92], NAVY); d.text((32, 62), "EXAMPLE: FAKE EMAIL", WHITE, nf(42), "lm"); d.text((32, 146), "Your bill is due", INK, nf(72), "lm"); d.rectangle([32, 200, 372, 276], (40, 90, 220)); d.text((202, 239), "PAY NOW", WHITE, nf(52), "mm")
    if x: tick(d, 570, 88, 84, False)
    return l
HD = {"h1": ("", "YOUR WEIGHT EXPOSED?"), "h2": ("", "YOUR WEIGHT EXPOSED?"), "a1": ("", "CALORIE APP YAZIO HACKED"), "w1": ("", "26.5 MILLION USERS AFFECTED"), "c1": ("", "MAY BE EXPOSED: BIRTHDAY"), "c2": ("", "MAY BE EXPOSED: WEIGHT"), "c3": ("", "MAY BE EXPOSED: BILLING INFO"), "a2": ("", "PASSWORDS NOT TAKEN"), "s1": ("", "WATCH FOR FAKE BILLS"), "s2": ("", "DO THESE 3 THINGS TODAY"), "t1": ("1", "DON’T TAP THE LINK"), "t2": ("2", "OPEN THE APP YOURSELF"), "t3": ("3", "NEVER EMAIL THESE"), "a3": ("3", "NEVER EMAIL THESE"), "e1": ("", "PROTECT YOUR FAMILY"), "e2": ("", "SAVE THESE 3 STEPS"), "e3": ("", "SHARE WITH YOUR FAMILY"), "a4": ("", "SHARE WITH YOUR FAMILY")}
CY = J.get("cardy", {})
def frame(i):
    k = max(j for j in range(len(CUT)) if F0[j] <= i); n = CUT[k][0]; a = F0[k] / FPS; t = i / FPS; im = Image.fromarray(frames(n)[i - F0[k]]); z = 1.07 if n == "a2" and t >= c(3, 3) - .06 else J[n].get("z", 1.) if n in J else 1.
    if z > 1.001: w, h = 720 / z, 1280 / z; x, y = (720 - w) / 2, (1280 - h) * .32; im = im.resize((W, H), Image.LANCZOS, (x, y, x + w, y + h))
    else: im = im.resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(1.6, 45, 2))
    if n == "w1": put(im, big(), 540, 400, pop(t, a + .02, .3))
    elif n == "a2" and t < c(3, 3) - .06:
        for j, (s, q) in enumerate((("PASSWORDS", c(3, 0)), ("FULL CARD NUMBERS", c(3, 1)))): put(im, row(s), 540, 930 + j * 118, pop(t, q, .22))
    elif n == "t1": put(im, billc(t >= c(5, 2)), 570, 1030, pop(t, c(5, 1), .22))
    elif n == "t2": put(im, row("YOUR PLAN: NO NEW BILL"), 540, 1140, pop(t, c(6, 2), .22))
    elif n in ("t3", "a3"):
        for j, (s, q) in enumerate((("PASSWORD", c(7, 1) + .7), ("CARD NUMBER", c(7, 2)))): put(im, row(s, 0, 480), *((790, 640 + j * 118) if n == "t3" else (540, 930 + j * 118)), pop(t, q, .22))
    elif n == "e2":
        for j, s in enumerate(("1. DON’T TAP THE LINK", "2. OPEN THE APP YOURSELF", "3. NEVER EMAIL PASSWORDS")): put(im, row(s), 540, 330 + j * 118, pop(t, a + .12 + j * .12, .22))
    h, th = HD[n], a
    if n == "a2" and t >= c(3, 3) - .06: h, th = ("", "NO MISUSE REPORTED SO FAR"), c(3, 3) - .06
    if n in ("h1", "h2", "a3", "a4"): th = -9
    im.paste(corner(), (0, 150), corner()); q = None
    for l in LN:
        for x in l["caps"]:
            if x[1] - .02 <= t < x[2] + .06 and not (x[1] < a - .1 and x[2] < a + .1): q = x
    lower(im, i, t, h, th, q and q[0])
    return im
def sound():
    s = Snd(TOTAL, 11); s.add(0, s.boom(), .30); s.add(0, s.low(2.1), .07); s.add(.2, s.riser(.8), .10); s.add(1.0, s.boom(), .30); s.add(1.0, s.swish(.2), .12)
    for n, a in CUT[2:]:
        if n not in ("a3", "a4"): s.add(a - .06, s.swish(.26), .11)
    s.add(2.24, s.boom(), .16); s.add(5.02, s.boom(), .24)
    for n, a in CUT[4:7]: s.add(a, s.pop(), .15)
    for q in (c(3, 0), c(3, 1), c(3, 3)): s.add(q, s.good(), .08)
    s.add(15.36, s.low(1.9), .05)
    for q in (c(5, 0), c(6, 0), c(7, 0)): s.add(q, s.ding(), .08)
    s.add(c(5, 1), s.pop(1.2), .14); s.add(c(5, 2), s.buzz(), .11); s.add(c(6, 2), s.good(), .09); s.add(c(7, 1) + .7, s.buzz(.2), .08); s.add(c(7, 2), s.buzz(.2), .08); s.add(27.5, s.boom(), .13)
    for j in range(3): s.add(30.07 + .12 + j * .12, s.pop(1 + j * .1), .12)
    s.add(c(9, 2) - .05, s.good(), .11); return s.o
m = sys.argv[1]
if m == "clips":
    for k, (n, _) in enumerate(CUT):                                      # 앵커는 16fps 그대로 제시간에, 나머지는 30fps 로 재생. 둘 다 1배속 + '조금, 많이' 박자 펴기
        if len(sys.argv) > 2 and n not in sys.argv[2].split(","): continue
        need = F0[k + 1] - F0[k]; f = os.path.join(H_, "후보v2", J[n]["file"] + ".mp4"); dst = os.path.join(B, f"k_{n}.mp4")
        if n[0] == "a": S = F0[k] / FPS - SV[n]["t0"] - J[n].get("late", 0)
        else: S = J[n].get("at", 0) / 30; g = os.path.join(B, "q.mp4"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-r", "30", "-i", f, "-c:v", "libx264", "-crf", "8", "-r", "30", g], check=True); f = g
        subprocess.run([r"D:\AI\ai-toolkit\env\python.exe", "-X", "utf8", r"H:\LUMIVANI\tools\떨림방지\컷길이맞추기.py", f, dst, "--sec", f"{need / FPS:.4f}", "--in", f"{S:.4f}", "--speed", "1.0"], check=True); subprocess.run([r"D:\AI\ai-toolkit\env\python.exe", "-X", "utf8", r"H:\LUMIVANI\tools\떨림방지\떨림검사.py", dst, "--cuts", "0"])
elif m == "sheet":
    ts = [float(x) for x in sys.argv[3].split(",")]; cc = int(sys.argv[4]); w = int(sys.argv[5]); h = round(w * 16 / 9); o = Image.new("RGB", (cc * w, -(-len(ts) // cc) * h))
    for j, t in enumerate(ts): o.paste(frame(min(NF - 1, round(t * FPS))).resize((w, h), Image.LANCZOS), (j % cc * w, j // cc * h))
    o.save(os.path.join(H_, "preview", sys.argv[2]), quality=88)
elif m == "part":
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "2", "-preset", "medium", "-crf", "17", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", os.path.join(B, f"p{sys.argv[2]}.mp4")], stdin=subprocess.PIPE)
    for i in range(int(sys.argv[3]), int(sys.argv[4])): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
else:
    if m == "make":
        N = 10; ed = [round(NF * j / N) for j in range(N + 1)]; ps = [subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(H_, "run.py"), "build.py", "part", str(j), str(ed[j]), str(ed[j + 1])]) for j in range(N)]; assert not any([p.wait() for p in ps])
        open(os.path.join(B, "l.txt"), "w").write("".join(f"file 'p{j}.mp4'\n" for j in range(N))); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(B, "l.txt"), "-c", "copy", os.path.join(B, "v.mp4")], check=True)
    finish(H_, T, TOTAL, sound(), r"H:\LUMIVANI\영상작업\mixkit-driving-ambition-32_bgm.mp3", F0[2] / FPS, os.path.join(B, "v.mp4"), os.path.join(ROOT, "final", "1228-01_final_v4.mp4"), os.path.join(ROOT, "final", "1228-01_mobile_v4.mp4"))

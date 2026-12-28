# -*- coding: utf-8 -*-
"""일상불편SF 2편 조립 + 합성 소리 (전부 직접 만든 소리, 그래픽카드 안 씀). python 조립.py 조립.json
{"out","cuts":[{"n","f":"영상/..","a","b","sp":배속,"smooth":1}],"snd":[["소리","컷 이름",컷 안의 초,세기,좌우 -1~1]]}"""
import sys, os, json, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); SR = 48000; rng = np.random.default_rng(11)
def ff(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, a)], check=True)
def flt(x, lo, hi, n=2): return sosfilt(butter(n, [lo, hi], "band", fs=SR, output="sos"), x)
def t(s): return np.arange(int(s*SR))/SR
def ns(s): return rng.normal(0, 1, int(s*SR))
def env(n, a, r): e = np.ones(n); a, r = int(a*SR), int(r*SR); e[:a] = np.linspace(0, 1, a)**.7; e[-r:] *= np.linspace(1, 0, r)**1.5; return e
def rev(x, d, w, lo=200, hi=5000): h = flt(ns(d), lo, hi)*np.exp(-t(d)*5/d); h /= np.sqrt((h**2).sum()); return np.r_[x, np.zeros(len(h)-1)]*(1-w)+fftconvolve(x, h)*w
def res(d, fs, q, g=None):
    """두드린 금속: 여러 울림이 줄어드는 소리"""
    x = t(d); return sum((g[i] if g else 1/(i+1)**.6)*np.sin(2*np.pi*f*x+i*1.7)*np.exp(-x*q*(1+.35*i)) for i, f in enumerate(fs))
def clunk():   # 드론 집게가 지붕을 잡는 철컥: 무거운 쿵 + 금속 울림 + 걸쇠 두 번
    x = t(.9); o = np.sin(2*np.pi*(62*x+4*np.exp(-x*45)))*np.exp(-x*13)*1.1+flt(ns(.9), 120, 1400)*np.exp(-x*38)*1.1+res(.9, (412, 687, 1130, 1790, 2630), 17)*.30+flt(ns(.9), 2000, 8000)*np.exp(-x*110)*.7
    k = flt(ns(.12), 900, 6500)*np.exp(-t(.12)*70)*.9+res(.12, (1450, 2310, 3400), 48)*.35
    for p, g in ((.075, .8), (.15, .5)): a = int(p*SR); o[a:a+len(k)] += k*g
    return rev(o, .5, .18)
def bigclunk():   # 비행기 빈칸에 꼭 맞게 끼워지는 소리: 더 낮고 크게, 뒤에 맑은 확인음
    x = t(1.3); o = np.sin(2*np.pi*(46*x+5*np.exp(-x*38)))*np.exp(-x*8)*1.5+flt(ns(1.3), 70, 900)*np.exp(-x*24)*1.4+res(1.3, (236, 398, 655, 1040, 1720), 11)*.36+flt(ns(1.3), 1500, 7000)*np.exp(-x*85)*.9
    k = flt(ns(.12), 700, 6000)*np.exp(-t(.12)*60)+res(.12, (980, 1660, 2900), 40)*.4
    for p, g in ((.09, .9), (.17, .65)): a = int(p*SR); o[a:a+len(k)] += k*g
    b = t(.8); c = (np.sin(2*np.pi*660*b)+.5*np.sin(2*np.pi*990*b))*np.exp(-b*6)*np.clip(b/.01, 0, 1)*.17; a = int(.34*SR); o[a:a+len(c)] += c; return rev(o, .8, .2)
def rush(): x = t(.55); return (flt(ns(.55), 250, 1800)+.5*flt(ns(.55), 1800, 6000))*(x/.55)**2.2*np.clip((.55-x)/.03, 0, 1)*1.2      # 캡슐이 쏙 올라가는 바람
def fall(): x = t(1.3); f = 150-70*x/1.3; return rotor(1.3, 0)*np.clip(x/.05, 0, 1)*np.exp(-x*2.4)*1.1
def thump(): x = t(.7); return np.sin(2*np.pi*(52*x+2.5*np.exp(-x*35)))*np.exp(-x*12)*.9+flt(ns(.7), 300, 3500)*np.exp(-x*9)*np.clip(x/.03, 0, 1)*.55      # 모래에 내려앉음
def sigh(): x = t(.8); return (flt(ns(.8), 500, 1500)+.4*flt(ns(.8), 1500, 4500))*np.sin(np.pi*np.clip(x/.8, 0, 1))**1.5*.55      # 한숨(말 없음)
def wheel(): x = t(.9); return (flt(ns(.9), 180, 1600)*(.6+.4*np.sign(np.sin(2*np.pi*17*x)))+.2*flt(ns(.9), 2500, 6000))*np.sin(np.pi*x/.9)**.6*.5
def ding():
    o = np.zeros(int(1.9*SR))
    for p, f in ((0, 784), (.42, 622)): x = t(1.3); a = int(p*SR); n = (np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*2*f*x)*np.exp(-x*4))*np.exp(-x*3.2)*np.clip(x/.008, 0, 1); o[a:a+len(n)] += n
    return rev(flt(o, 300, 3500), 1.6, .5)*.5
def step(): x = t(.16); return rev(flt(ns(.16), 90, 1100)*np.exp(-x*42)*1.2, .25, .2)
def board(): x = t(.3); return np.sin(2*np.pi*(95*x+2*np.exp(-x*40)))*np.exp(-x*18)*.8+flt(ns(.3), 150, 1200)*np.exp(-x*30)*.6      # 캡슐 바닥을 디딤
def sand(): x = t(.22); return flt(ns(.22), 500, 5200)*np.sin(np.pi*np.clip(x/.22, 0, 1))**.7*np.exp(-x*9)*(.7+.3*rng.random(len(x)))*1.3
def sip(): x = t(.4); return flt(ns(.4), 1800, 6000)*np.sin(np.pi*x/.4)**2*(1+.5*np.sin(2*np.pi*23*x))*.35
def ice(): return rev(sum(np.r_[np.zeros(int(p*SR)), res(.3, (2850*f, 4720*f, 6900*f), 26)*g, np.zeros(int((.2-p)*SR))] for p, f, g in ((0, 1, .5), (.07, 1.13, .3), (.17, .94, .25))), .3, .15)*.6
def gull():
    o = np.zeros(int(1.5*SR))
    for p, d, f in ((0, .34, 1500), (.42, .26, 1650), (.75, .22, 1580)): x = t(d); u = x/d; ph = 2*np.pi*np.cumsum(f*(1+.28*np.sin(np.pi*u)-.22*u))/SR; a = int(p*SR); o[a:a+len(x)] += (np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph))*np.sin(np.pi*u)**.7*(.8+.2*np.sin(2*np.pi*38*x))
    return rev(flt(o, 900, 6000), 1.2, .45)*.35
def bird():
    o = np.zeros(int(1.2*SR))
    for k in range(6): d = rng.uniform(.05, .11); x = t(d); f = rng.uniform(3200, 4600); a = int((k*.16+rng.uniform(0, .04))*SR); o[a:a+len(x)] += np.sin(2*np.pi*(f*x+rng.choice([-1, 1])*5200*x*x))*np.sin(np.pi*x/d)**2*rng.uniform(.4, 1)
    return rev(o, .7, .35)*.28
def rotor(d, up=0):
    """큰 날개 4개: 낮은 날개 소리(서로 조금 다른 빠르기) + 바람"""
    n = int(d*SR); x = np.arange(n)/SR; o = 0
    for f, p in ((84, 0), (87.5, 1), (90.2, 2), (92.8, 3)): ph = 2*np.pi*f*(1+up*np.clip(x/d, 0, 1))*x+p; o = o+sum(np.sin(h*ph+h)/h**1.05 for h in (1, 2, 3, 4, 5, 7))*.16
    w = flt(ns(d+.1), 160, 1500)[:n]*(.7+.3*np.sin(2*np.pi*21*x)); return o*.55+w*.8+flt(ns(d+.1), 1500, 6000)[:n]*.12
def babble(d):
    """사람 많은 곳의 웅성거림: 목소리 울림만 겹친 것이라 알아들을 말은 없다"""
    n = int(d*SR); x = np.arange(n)/SR; o = np.zeros(n)
    for _ in range(26):
        f0 = rng.choice([rng.uniform(95, 140), rng.uniform(180, 240)]); r = rng.uniform(3.2, 5.2); ph = 2*np.pi*np.cumsum(f0*(1+.08*np.sin(2*np.pi*rng.uniform(.4, 1.2)*x+rng.uniform(0, 6))))/SR; v = np.tanh(3*np.sin(ph)+2*np.sin(2*ph)); c = rng.uniform(420, 850); o += flt(v, c*.7, c*1.4)*np.clip(np.sin(2*np.pi*r*x+rng.uniform(0, 6))+.25, 0, 1)*np.clip(np.sin(2*np.pi*rng.uniform(.15, .4)*x+rng.uniform(0, 6))+.6, 0, 1)*rng.uniform(.3, 1)
    o = rev(o, 1.6, .6)[:n]; return o/np.abs(o).max()*.42
def waves(x, d):
    n = len(x); e = .35+.65*np.clip(np.sin(2*np.pi*x/3.7-.6), 0, 1)**1.4; return flt(ns(d+.2), 250, 2200)[:n]*.17*e+flt(ns(d+.2), 1800, 7500)[:n]*.07*e**2+flt(ns(d+.2), 60, 300)[:n]*.08
def bed(k, d):
    n = int(d*SR); x = np.arange(n)/SR-.06; N = lambda lo, hi: flt(ns(d+.2), lo, hi)[-n:]; I = lambda *p: np.interp(x, [q[0] for q in p], [q[1] for q in p])
    if k == "c1": return babble(d)*1.25+N(90, 500)*.06+N(1500, 5000)*.010
    if k == "c2": return N(80, 420)*.16+N(2000, 6000)*.03
    if k == "c3": return N(80, 420)*.045+rotor(d, .12)*I((0, .10), (1.05, .50), (1.45, .46), (1.8, .70), (3.6, .42))
    if k == "c4": return (N(150, 900)*.30+N(900, 4000)*.10+N(45, 160)*.30)*I((0, .85), (2.2, .95), (3, .8), (5, .7))+rotor(d)*I((0, .30), (1.7, .48), (2.4, .40), (3.3, .05), (5, 0))
    if k == "c5": return N(50, 240)*.24+N(350, 900)*.035+np.sin(2*np.pi*110*x)*.008
    if k == "c6": return waves(x, d)*.9+rotor(d)*I((0, .60), (1.6, .58), (1.95, .42), (3, .16))
    return waves(x, d)*1.5+N(80, 300)*.03
BED = {k: k for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c7b")}
def main():
    c = json.load(open(sys.argv[1], encoding="utf-8")); D = os.path.join(H, "_작업"); os.makedirs(D, exist_ok=True); ps = []; at = {}; L = 0
    for i, k in enumerate(c["cuts"]):
        N = round((k["b"]-k["a"])/k.get("sp", 1)*30); p = os.path.join(D, "p%d.mp4" % i); at[k["n"]] = (L, N/30); L += N/30
        vf = "trim=start=%s,setpts=(PTS-STARTPTS)/%s," % (k["a"], k.get("sp", 1))+("minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=umh:mb_size=16:search_param=48:vsbmc=1," if k.get("smooth") else "fps=30,")+"tpad=stop_mode=clone:stop_duration=1,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1"+(","+k["vf"] if k.get("vf") else "")
        ps.append((p, subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(R, k["f"]), "-vf", vf, "-frames:v", str(N), "-an", "-r", "30", "-c:v", "libx264", "-crf", "13", "-preset", "fast", "-pix_fmt", "yuv420p", p])))
    assert all(q.wait() == 0 for _, q in ps); n = int(L*SR); o = np.zeros((n+SR*3, 2))
    for nm, (s, d) in at.items():
        x = .06; b = bed(BED[nm], d+2*x); e = np.minimum(1, np.minimum(np.arange(len(b)), np.arange(len(b))[::-1])/(2*x*SR)); b = b*e; i = int((s-x)*SR); j = max(0, -i)
        r = np.roll(b, 397); o[i+j:i+len(b), 0] += b[j:]; o[i+j:i+len(b), 1] += .7*b[j:]+.3*r[j:]
    for k, nm, s, g, p in c["snd"]:
        z = globals()[k]()*g*.5; i = int((at[nm][0]+s)*SR); m = min(len(z), len(o)-i); o[i:i+m, 0] += z[:m]*np.sqrt((1-p)/2)*1.2; o[i:i+m, 1] += z[:m]*np.sqrt((1+p)/2)*1.2
    o = np.tanh(o[:n]*1.1); o[-int(.4*SR):] *= np.linspace(1, 0, int(.4*SR))[:, None]; w = os.path.join(D, "s.wav"); wavfile.write(w, SR, (o*30000).astype("int16")); g = 0
    for _ in range(3):
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", w, "-af", "volume=%.2fdB,alimiter=limit=0.8:level=0,ebur128" % g, "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr; g += -15-float(e.split("Summary:")[1].split("I:")[1].split("LUFS")[0])
    open(os.path.join(D, "l.txt"), "w", encoding="utf-8").write("".join("file '%s'\n" % os.path.basename(p) for p, _ in ps)); u = os.path.join(R, c["out"]); os.makedirs(os.path.dirname(u), exist_ok=True)
    ff("-f", "concat", "-safe", 0, "-i", os.path.join(D, "l.txt"), "-i", w, "-af", "volume=%.2fdB,alimiter=limit=0.8:level=0" % g, "-ar", SR, "-c:v", "libx264", "-crf", 17, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", "%.4f" % L, u+".mp4")
    ff("-i", u+".mp4", "-vf", "scale=720:1280", "-c:v", "libx264", "-b:v", "%dk" % (4.6*8192/L-128), "-maxrate", "4M", "-bufsize", "6M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", u+"_휴대폰용.mp4"); print("완료 %.2f초" % L, at)
if __name__ == "__main__": main()

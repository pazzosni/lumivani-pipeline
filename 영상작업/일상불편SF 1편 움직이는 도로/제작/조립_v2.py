# -*- coding: utf-8 -*-
"""일상불편SF 1편 조립 + 합성 소리 (전부 직접 만든 소리, 그래픽카드 안 씀). python 조립.py 조립.json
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
def horn(f1, f2, d):
    x = t(d); v = sum(np.tanh(2.2*np.sin(2*np.pi*f*x+.4*np.sin(2*np.pi*f*2*x)))+.35*np.sin(2*np.pi*f*3*x) for f in (f1, f2)); return rev(flt(v, 300, 3200)*env(len(x), .02, .07), .9, .45)*.35
def horn_a(): return horn(420, 510, .55)
def horn_b(): return np.r_[horn(350, 440, .2)[:int(.33*SR)], horn(350, 440, .75)]
def horn_c(): return flt(horn(470, 560, .9), 200, 1300)*1.3
def thud(): x = t(.3); return np.sin(2*np.pi*(75*x+3*np.exp(-x*40)))*np.exp(-x*22)*.8+flt(ns(.3), 100, 700)*np.exp(-x*40)*.9
def power():   # 초록 선이 켜지는 소리: 딸깍 + 짧게 올라가는 맑은 음
    x = t(1.0); f = 330+330*np.clip(x/.35, 0, 1)**.6; ph = 2*np.pi*np.cumsum(f)/SR; return rev((np.sin(ph)+.35*np.sin(2*ph)+.15*np.sin(3.01*ph))*env(len(x), .03, .6)*.4+flt(ns(1.0), 1800, 7000)*np.exp(-x*120)*.8, .8, .3)
def whoosh(): x = t(1.6); m = np.clip(x/.8, 0, 1)*np.clip((1.6-x)/.8, 0, 1); return (flt(ns(1.6), 200, 900)+.5*flt(ns(1.6), 900, 3000)*m)*m**1.3
def cup(): x = t(.14); return flt(ns(.14), 500, 2800)*np.exp(-x*55)*.8
def sip(): x = t(.4); return flt(ns(.4), 1800, 6000)*np.sin(np.pi*x/.4)**2*(1+.5*np.sin(2*np.pi*23*x))*.35
def latch(): a = t(.09); k = flt(ns(.09), 900, 6000)*np.exp(-a*90); o = np.zeros(int(.4*SR)); o[:len(k)] += k; i = int(.13*SR); o[i:i+len(k)] += k*.7; return rev(o, .35, .25)
def door(): x = t(.9); f = 190+70*np.sin(2*np.pi*.8*x); return flt(ns(.9), 120, 500)*np.sin(np.pi*x/.9)*.5+np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*x/.9)**2*.05
def step(): x = t(.16); return rev(flt(ns(.16), 90, 1100)*np.exp(-x*42)*1.2, .25, .2)
def chair(): x = t(.3); return flt(ns(.3), 250, 1600)*np.sin(np.pi*x/.3)*(.6+.4*np.sin(2*np.pi*38*x))*.5
def bubble():
    o = np.zeros(int(2.6*SR))
    for _ in range(38): d = .05; x = t(d); f = rng.uniform(350, 900); i = int(rng.uniform(0, 2.5)*SR); o[i:i+len(x)] += np.sin(2*np.pi*(f*x+f*4*x*x))*np.sin(np.pi*x/d)**2*rng.uniform(.2, .8)
    return o*.3+flt(ns(2.6), 2500, 7000)*.03
def bed(k, d):
    n = int(d*SR); x = np.arange(n)/SR; N = lambda lo, hi: flt(ns(d+.2), lo, hi)[-n:]
    if k == "jam": return sum(np.tanh(1.5*sum(np.sin(2*np.pi*f*h*(x+.0015*np.sin(2*np.pi*r*x))+h)/h for h in (1, 2, 3, 5))) for f, r in ((27, 1.3), (31.5, .9), (36, 1.7)))*.05+N(60, 350)*.10+N(500, 2500)*.02
    if k == "glide": return N(120, 700)*(.13+.03*np.sin(2*np.pi*.4*x))+N(1000, 3500)*.022+(np.sin(2*np.pi*98*x)+.5*np.sin(2*np.pi*147*x+1)+.25*np.sin(2*np.pi*196*x))*.028
    if k == "cabin": return N(60, 280)*.14+N(400, 900)*.012+np.sin(2*np.pi*98*x)*.012
    return N(80, 400)*.022+N(1500, 5000)*.004+np.sin(2*np.pi*120*x)*.002
BED = {"c1": "jam", "c2": "jam", "c3": "jam", "c4": "glide", "c5": "glide", "c6": "cabin", "c7": "room", "c7b": "room"}
_bed = bed; LV = {"jam": 1.1, "glide": 1.9, "cabin": 2.4, "room": 3.5}
def bed(k, d): return _bed(k, d)*LV[k]
def main():
    c = json.load(open(sys.argv[1], encoding="utf-8")); D = os.path.join(H, "_작업_v2"); os.makedirs(D, exist_ok=True); ps = []; at = {}; L = 0
    for i, k in enumerate(c["cuts"]):
        N = round((k["b"]-k["a"])/k.get("sp", 1)*30); p = os.path.join(D, "p%d.mp4" % i); at[k["n"]] = (L, N/30); L += N/30
        vf = "trim=start=%s,setpts=(PTS-STARTPTS)/%s," % (k["a"], k.get("sp", 1))+("minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if k.get("smooth") else "fps=30,")+"tpad=stop_mode=clone:stop_duration=1,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1"+(","+k["vf"] if k.get("vf") else "")
        ps.append((p, subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(R, k["f"]), "-vf", vf, "-frames:v", str(N), "-an", "-r", "30", "-c:v", "libx264", "-crf", "13", "-preset", "fast", "-pix_fmt", "yuv420p", p])))
    assert all(q.wait() == 0 for _, q in ps); n = int(L*SR); o = np.zeros((n+SR*3, 2))
    for nm, (s, d) in at.items():
        x = .06; b = bed(BED[nm], d+2*x); e = np.minimum(1, np.minimum(np.arange(len(b)), np.arange(len(b))[::-1])/(2*x*SR)); b = b*e; i = int((s-x)*SR); j = max(0, -i)
        if nm == "c3":   # 길이 켜지면 엔진 소리가 잦아들고 미끄러지는 소리로 바뀐다
            y = np.arange(len(b))/SR; f = np.clip((y-.6)/1.0, 0, 1); b = b*(1-f)+bed("glide", d+2*x)[:len(b)]*f*e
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

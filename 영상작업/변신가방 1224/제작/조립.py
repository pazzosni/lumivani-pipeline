# -*- coding: utf-8 -*-
"""이어 붙이기 + 합성 소리. python 조립.py 조립_공항.json   (그래픽카드 안 씀)
{"out":"final/이름","cuts":[{"f":"영상/c1.mp4","a":시작초,"b":끝초,"smooth":1,"sp":배속,"hold":끝에서 멈출 초,"flash":1(앞머리 번쩍),"rev":1(거꾸로),"s":[[소리, 이 컷 안에서의 초, 세기]],"z":확대,"zx","zy":확대 중심 0~1}],"snd":[["step|click|servo|clank|slam|engine|away|arrive|rotor|flyby|put", 초, 세기]],"amb":0.05}"""
import sys, os, json, subprocess, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); SR = 48000; rng = np.random.default_rng(7)
def ff(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, a)], check=True)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
def t(s): return np.arange(int(s*SR))/SR
def ns(s): return rng.normal(0, 1, int(s*SR))
def ring(fs, s, d): x = t(s); return sum(np.sin(2*np.pi*f*x+i)*np.exp(-x*d*(1+.3*i)) for i, f in enumerate(fs))/len(fs)
def step(): x = t(.16); return bp(ns(.16), 150, 1800)*np.exp(-x*45)*1.5
def click(): x = t(.12); return ring([1900, 3100], .12, 60)+bp(ns(.12), 2000, 8000)*np.exp(-x*160)
def servo(): x = t(.7); f = 260+520*x/.7; ph = 2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(5.02*ph))*.22*np.sin(np.pi*x/.7)**.5+bp(ns(.7), 1500, 5000)*.06*np.sin(np.pi*x/.7)**.5
def clank(): x = t(.35); return ring([410, 977, 1630, 2710], .35, 17)*1.2+bp(ns(.35), 800, 6000)*np.exp(-x*70)*.9
def slam(): x = t(.8); return np.sin(2*np.pi*(48*x+8*np.exp(-x*14)))*np.exp(-x*6)*1.6+bp(ns(.8), 60, 500)*np.exp(-x*14)*2+np.pad(clank()*.5, (0, len(x)-int(.35*SR)))
def motor(s, f0, f1):
    x = t(s); f = f0+(f1-f0)*(x/s)**1.4; ph = 2*np.pi*np.cumsum(f)/SR
    return np.tanh(1.8*sum(np.sin(k*ph+k)/k for k in (1, 2, 3, 4, 6)))*.5+bp(ns(s), 80, 900)*.25
def engine(): s = 1.1; x = t(s); return motor(s, 55, 90)*np.minimum(1, x/.12)*np.minimum(1, (s-x)/.3)
def away(): s = 2.4; x = t(s); return motor(s, 80, 260)*np.minimum(1, x/.1)*np.exp(-np.maximum(0, x-.9)*1.8)
def arrive(): s = 1.8; x = t(s); return motor(s, 210, 60)*np.minimum(1, (x/1.0)**2+.05)*np.minimum(1, (s-x)/.35)
def put(): x = t(.25); return np.sin(2*np.pi*95*x)*np.exp(-x*28)*1.1+bp(ns(.25), 200, 2500)*np.exp(-x*55)*1.3
def blades(s, f0, f1, up):
    x = t(s); f = f0+(f1-f0)*np.minimum(1, x/up); ph = np.cumsum(f)/SR; b = np.exp(-(ph % 1)*5)
    return b*(bp(ns(s), 60, 420)*2.2+.7*np.sin(2*np.pi*52*x))+np.sin(2*np.pi*np.cumsum(f*38)/SR)*.05+bp(ns(s), 500, 2500)*.12*(.4+b)
def rotor(): s = 4.2; x = t(s); return blades(s, 3, 13, 1.3)*np.minimum(1, x/.8)*np.minimum(1, (s-x)/.3)
def flyby(): s = 4.0; x = t(s); return blades(s, 13, 12.4, 2)*np.minimum(1, x/.15)*np.exp(-x*.55)
def sound(c, L):
    n = int(L*SR); o = bp(ns(L), 90, 700)[:n]; o = o/np.abs(o).max()*c.get("amb", .05)*(1+.3*np.sin(np.arange(n)/SR*1.1)); o = o+bp(ns(L), 1200, 3500)[:n]*c.get("amb", .05)*.08
    for k, at, g in c["snd"]:
        s = globals()[k]()*g*.45; i = int(at*SR); m = min(len(s), n-i)
        if m > 0: o[i:i+m] += s[:m]
    o = np.tanh(o); o[-int(.25*SR):] *= np.linspace(1, 0, int(.25*SR)); d = int(.011*SR)
    return np.stack([o, .85*o+.15*np.r_[np.zeros(d), o[:-d]]], 1)
def main():
    c = json.load(open(sys.argv[1], encoding="utf-8")); W = os.path.join(H, "_작업"); os.makedirs(W, exist_ok=True); L = 0; ps = []
    for i, k in enumerate(c["cuts"]):
        d = round(((k["b"]-k["a"])/k.get("sp", 1)+k.get("hold", 0))*30)/30; p = os.path.join(W, "p%d.mp4" % i); vf = "trim=%s:%s,%ssetpts=(PTS-STARTPTS)/%s," % (k["a"], k["b"], "setpts=PTS-STARTPTS,reverse," if k.get("rev") else "", k.get("sp", 1))
        if k.get("z"): vf += "crop=iw/{0}:ih/{0}:(iw-iw/{0})*{1}:(ih-ih/{0})*{2},".format(k["z"], k.get("zx", .5), k.get("zy", .5))
        vf += ("minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if k.get("smooth") else "fps=30,")+"setpts=N/(30*TB),tpad=stop_mode=clone:stop_duration=1,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1"
        if k.get("flash"): vf += ",eq=brightness='0.45*max(0,1-t/0.13)':eval=frame"
        ff("-i", os.path.join(R, k["f"]), "-vf", vf, "-frames:v", round(d*30), "-an", "-r", 30, "-c:v", "libx264", "-crf", 14, "-preset", "fast", "-pix_fmt", "yuv420p", p); ps.append(p); c.setdefault("snd", []).extend([q[0], L+q[1], q[2]] for q in k.get("s", [])); L += d
    open(os.path.join(W, "l.txt"), "w", encoding="utf-8").write("".join("file '%s'\n" % os.path.basename(p) for p in ps))
    wavfile.write(os.path.join(W, "s.wav"), SR, (sound(c, L)*32000).astype("int16")); o = os.path.join(R, c["out"]); os.makedirs(os.path.dirname(o), exist_ok=True)
    gain = 0
    for _ in range(3):
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(W, "s.wav"), "-af", "volume=%.2fdB,alimiter=limit=0.8:level=0,ebur128" % gain, "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
        gain += -15-float(e.split("Summary:")[1].split("I:")[1].split("LUFS")[0])
    ff("-f", "concat", "-safe", 0, "-i", os.path.join(W, "l.txt"), "-i", os.path.join(W, "s.wav"), "-af", "volume=%.2fdB,alimiter=limit=0.8:level=0" % gain, "-ar", SR, "-c:v", "libx264", "-crf", 17, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", "%.4f" % L, o+".mp4")
    ff("-i", o+".mp4", "-vf", "scale=720:1280", "-c:v", "libx264", "-b:v", "%dk" % (4.6*8192/L-128), "-maxrate", "5M", "-bufsize", "8M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", o+"_휴대폰용.mp4"); print("완료 %.2f초" % L)
if __name__ == "__main__": main()

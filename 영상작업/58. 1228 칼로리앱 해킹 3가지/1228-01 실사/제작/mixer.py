# -*- coding: utf-8 -*-
"""1228 두 편 공통 소리: 목소리 놓기, 합성 효과음, BGM(나레이션보다 12dB 아래), 음량 맞추기, 휴대폰용 만들기"""
import os, json, subprocess
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
SR = 48000; pi = np.pi
class Snd:
    def __init__(s, total, seed=7): s.r = np.random.default_rng(seed); s.T = total; s.o = np.zeros(int(total * SR))
    def add(s, q, x, a): i = max(0, int(q * SR)); x = x[:max(0, len(s.o) - i)]; s.o[i:i + len(x)] += x * a
    X = staticmethod(lambda d: np.arange(int(d * SR)) / SR); nm = staticmethod(lambda x: x / (np.abs(x).max() + 1e-9))
    def nz(s, d): return s.r.standard_normal(int(d * SR))
    def bp(s, x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F, len(x))
    def ton(s, f, d, k): x = s.X(d); return np.sin(2 * pi * f * x) * np.exp(-x * k) * np.minimum(1, x / .003)
    def sl(s, a, b, d, k): x = s.X(d); return np.sin(2 * pi * np.cumsum(b + (a - b) * np.exp(-x * 18)) / SR) * np.exp(-x * k) * np.minimum(1, x / .002)
    def swish(s, d=.3): return s.nm(s.bp(s.nz(d), 500, 7500) * np.sin(pi * s.X(d) / d) ** 2)
    def pop(s, f=1.): return s.sl(280 * f, 900 * f, .13, 26)
    def boom(s): return s.nm(np.tanh(2.5 * s.sl(190, 45, .8, 5)) + .7 * s.bp(s.nz(.8), 60, 3000) * np.exp(-s.X(.8) * 13))
    def clack(s): x = s.X(.12); return s.nm(s.bp(s.nz(.12), 1800, 9000) * np.exp(-x * 90) + .8 * s.ton(2350, .12, 45) + .6 * s.ton(3610, .12, 60) + .5 * s.ton(640, .12, 50))
    def tick(s, f=2100): return s.ton(f, .05, 110)
    def ding(s): return s.nm(s.ton(1318, .7, 7) + .5 * s.ton(2637, .7, 10) + .3 * s.ton(3951, .7, 14))
    def good(s): o = np.zeros(int(.8 * SR)); a = s.ton(880, .6, 9); b = s.ton(1318, .7, 7); o[:len(a)] += a; i = int(.09 * SR); o[i:i + len(b)] += b[:len(o) - i]; return s.nm(o)
    def buzz(s, d=.28): x = s.X(d); return s.nm(np.tanh(3 * np.sin(2 * pi * 155 * x) + 2 * np.sin(2 * pi * 196 * x)) * np.minimum(1, np.minimum(x, d - x) / .008))
    def coin(s): return s.nm(s.ton(1980, .3, 14) + .8 * s.ton(2640, .3, 11))
    def riser(s, d): x = s.X(d); return s.nm(s.bp(s.nz(d), 300, 5000) * (x / d) ** 2.2)
    def low(s, d): x = s.X(d); return s.nm((np.sin(2 * pi * 55 * x) + .6 * np.sin(2 * pi * 58.3 * x) + .3 * np.sin(2 * pi * 110 * x)) * np.minimum(1, x / .02) * np.minimum(1, (d - x) / .15))
def measure(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Summary:")[-1]
    return float(e.split("I:")[1].split("LUFS")[0]), float(e.split("Peak:")[1].split("dBFS")[0])
def voice(H_, T, total):
    o = np.zeros(int(total * SR))
    for l in T["lines"]:
        a, r = sf.read(os.path.join(H_, "_build", f"l{l['i']}.wav")); a = resample_poly(a, SR // r, 1); k = np.abs(a).max() + 1e-9; a = np.tanh(a / k * 1.3) * .5; i = int(l["start"] * SR); o[i:i + len(a)] += a[:len(o) - i]
    return o
def finish(H_, T, total, fx, bgm, t0, vid, out, mob, below=12.):
    B = os.path.join(H_, "_build"); vo = voice(H_, T, total); a = os.path.join(B, "vo.wav"); b = os.path.join(B, "bgm.wav"); sf.write(a, vo, SR, subtype="FLOAT"); d = total - t0
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bgm, "-t", f"{d:.3f}", "-af", f"afade=t=in:d=0.25,afade=t=out:st={d-1.4:.3f}:d=1.4", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", b], check=True)
    g = 10 ** ((measure(a)[0] - below - measure(b)[0]) / 20); m = sf.read(b)[0] * g; i = int(t0 * SR); mix = vo + fx; n = min(len(m), len(mix) - i); mix[i:i + n] += m[:n]; w = os.path.join(B, "mix.wav"); sf.write(w, mix, SR, subtype="FLOAT"); q = 0.
    for _ in range(7):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={q:.2f}dB,aresample=192000,alimiter=limit=0.80:level=false:attack=3:release=60,aresample=48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", out], check=True); I, P = measure(out)
        if abs(I + 15) < .15: break
        q += -15 - I
    br = int(5.4e6 * 8 / total / 1000) - 128
    for k in (1, 2): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-b:v", f"{br}k", "-pass", str(k), "-passlogfile", os.path.join(B, "2p"), "-pix_fmt", "yuv420p", *(["-an", "-f", "null", "NUL"] if k == 1 else ["-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", mob])], check=True)
    print(f"{out}\n길이 {total:.2f}초 / {I} LUFS / 최대 {P} dBTP / {os.path.getsize(out)/1e6:.1f}MB / 휴대폰용 {os.path.getsize(mob)/1e6:.1f}MB")

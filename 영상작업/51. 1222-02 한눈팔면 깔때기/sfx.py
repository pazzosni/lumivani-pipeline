# -*- coding: utf-8 -*-
"""1222-02 효과음(직접 합성, 48kHz 모노). 저작권 걱정 없는 소리만."""
import numpy as np
SR = 48000; rng = np.random.default_rng(1222)
def tt(d): return np.arange(int(d * SR)) / SR
def nz(d): return rng.standard_normal(int(d * SR))
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def norm(x, a): return x / (np.abs(x).max() + 1e-9) * a
def att(x, a=.002): k = max(1, int(a * SR)); x = x.copy(); x[:k] *= np.linspace(0, 1, k); return x
def glide(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def pop(a=.35): x = tt(.09); return norm(att(glide(380 + 900 * (x / .09) ** .5) * np.exp(-x * 38)), a)
def ding(a=.25, f0=1975): x = tt(.6); return norm(att((np.sin(2*np.pi*f0*x) + .5*np.sin(2*np.pi*f0*1.5*x)*np.exp(-x*6) + .25*np.sin(2*np.pi*f0*2.76*x)*np.exp(-x*14)) * np.exp(-x * 6)), a)
def mix(parts, d):
    o = np.zeros(int(d * SR))
    for t0, s in parts: i = int(t0 * SR); s = s[:len(o) - i]; o[i:i + len(s)] += s
    return o
def heart(a=.35):                                  # 심쿵 '두근' + 또로롱
    return norm(mix([(0, ding(.5, 1568)), (.09, ding(.5, 1976)), (.18, ding(.6, 2637))], .8), a)
def shimmer(a=.3, d=1.3): return norm(mix([(k * .07, ding(.5 - .04 * k, 1760 * 2 ** (n / 12))) for k, n in enumerate((0, 4, 7, 12, 16, 19, 24))], d), a)
def whoosh(a=.35, d=.3):
    x = tt(d); return norm(bp(nz(d), 500, 3200) * np.sin(np.pi * x / d) ** 2, a)
def bonk(a=.8):                                     # 속 빈 나무 '뽁/BONK'
    x = tt(.28); return norm(att(glide(430 - 160 * np.minimum(1, x / .08)) * np.exp(-x * 19) + .5 * np.sin(2*np.pi*910*x) * np.exp(-x * 45) + bp(nz(.28), 800, 4000) * np.exp(-x * 150) * .5, .0008), a)
def slide(a=.2, d=.55, f0=700, f1=1250):            # 눈이 스르륵: 슬라이드 휘파람
    x = tt(d); u = x / d; return norm(glide(f0 + (f1 - f0) * u ** 1.5 + 14 * np.sin(2*np.pi*7*x)) * np.sin(np.pi * u) ** .6, a)
def stop(a=.5):                                     # 음악이 '끼익' 멈춤
    x = tt(.38); return norm(att(glide(1500 * (1 - x / .38) ** 2 + 90) * np.exp(-x * 5) * .5 + bp(nz(.38), 700, 5000) * np.exp(-x * 9) * .6), a)
def cone_pop(a=.75):                                # 깔때기 '뿅!'
    x = tt(.35); return norm(att(glide(260 + 1500 * np.minimum(1, x / .11) ** 1.3 + 40 * np.sin(2*np.pi*24*x)) * np.exp(-x * 11), .001) + mix([(.0, pop(.7))], .35), a)
def creak(a=.16, d=1.0):                            # 플라스틱 깔때기 돌아가는 '끼이익'
    x = tt(d); f = 520 + 160 * np.sin(np.pi * x / d) + 25 * np.sin(2*np.pi*6*x); s = glide(f) + .5 * glide(2 * f) + .3 * glide(3 * f)
    return norm(s * (.5 + .5 * np.abs(np.sin(2*np.pi*17*x))) * np.sin(np.pi * x / d) ** .7, a)
def boom(a=.9, d=1.6):                              # 드라마 '쿵—'
    x = tt(d); return norm(att(glide(95 * np.exp(-x * 2.2) + 40) * np.exp(-x * 3) + .35 * glide(190 * np.exp(-x * 3) + 78) * np.exp(-x * 5) + bp(nz(d), 60, 900) * np.exp(-x * 16) * .35), a)
def stringer(a=.3, d=1.7):                          # 끝: 비장한 낮은 화음
    x = tt(d); s = sum(np.sin(2*np.pi*f*x) / k + .4*np.sin(4*np.pi*f*x)/k for k, f in enumerate((110, 164.8, 220, 261.6), 1)); return norm(s * np.minimum(1, x / .06) * np.minimum(1, (d - x) / .5), a)
def crickets(a=.06, d=1.0):
    o = np.zeros(int(d * SR)); t0 = .15
    while t0 < d - .2:
        for p in range(3): x = tt(.028); i = int((t0 + p * .045) * SR); o[i:i+len(x)] += np.sin(2*np.pi*4350*x) * np.sin(np.pi * x / .028) ** 2
        t0 += .5
    return norm(o, a)
def city(d, a=.03):                                 # 낮은 거리 소음 + 스쿠터 공회전
    x = tt(d); idle = np.sin(2*np.pi*47*x) * (.6 + .4 * np.sin(2*np.pi*11.75*x)); return norm(bp(nz(d), 90, 900) * .5 + idle, a)

rng = np.random.default_rng(1218)
def tt(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi):                            # 간단한 FFT 대역 통과
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def nz(d): return rng.standard_normal(int(d * SR))
def att(x, a=.004):
    k = max(1, int(a * SR)); x = x.copy(); x[:k] *= np.linspace(0, 1, k); return x
def norm(x, a): return x / (np.abs(x).max() + 1e-9) * a

def s_tak(a=.55):                              # 깡통 '탁'
    x = tt(.18); body = np.sin(2 * np.pi * 520 * x) * np.exp(-x * 40) + .6 * np.sin(2 * np.pi * 1310 * x) * np.exp(-x * 55)
    return norm(att(body + bp(nz(.18), 1500, 6000) * np.exp(-x * 90) * 1.5, .001), a)
def s_thud(a=.6, f0=95, d=.3):                 # 바닥에 '쿵/털썩'
    x = tt(d); s = np.sin(2 * np.pi * (f0 * x - f0 * .35 * x ** 2 / d)) * np.exp(-x * 13) + bp(nz(d), 150, 1500) * np.exp(-x * 30) * .7
    return norm(att(s, .002), a)
def s_whoosh(d=.35, a=.4, lo=500, hi=2600, up=False):   # '슝' / 커지는 '슈우웅'
    x = tt(d); n = nz(d); out = np.zeros_like(x); seg = int(.04 * SR)
    for i in range(0, len(x), seg // 2):
        u = i / len(x); c = lo + (hi - lo) * (u if up else math.sin(math.pi * u))
        w = np.hanning(seg)[:len(x) - i] if i + seg > len(x) else np.hanning(seg)
        out[i:i + len(w)] += bp(n[i:i + len(w)], c * .6, c * 1.5) * w
    env = (x / d) ** 2.2 if up else np.sin(np.pi * x / d) ** 1.5
    if up: env = env * np.minimum(1, (d - x) / .05)
    return norm(out * env, a)
def s_squeak(d=.9, a=.28, f0=1150, f1=820):     # 털이 냉장고 문에 쓸리는 '끼이익'
    x = tt(d); f = f0 + (f1 - f0) * x / d + 40 * np.sin(2 * np.pi * 7 * x) + np.cumsum(rng.standard_normal(len(x))) * .05
    ph = 2 * np.pi * np.cumsum(f) / SR; s = np.sin(ph) + .45 * np.sin(2 * ph) + .25 * np.sin(3 * ph)
    rough = .6 + .4 * np.abs(np.sin(2 * np.pi * 23 * x + np.sin(2 * np.pi * 3 * x)))
    env = np.minimum(1, x / .04) * np.minimum(1, (d - x) / .12)
    return norm(s * rough * env + bp(nz(d), 2000, 7000) * .08 * env, a)
def s_splat(a=.75):                            # '철퍼덕'
    x = tt(.45); low = np.sin(2 * np.pi * (85 * x - 25 * x ** 2)) * np.exp(-x * 11)
    wet = bp(nz(.45), 300, 3500) * np.exp(-x * 18) * (1 + .6 * np.sin(2 * np.pi * 31 * x)); s = low + wet * .9
    for k in (.03, .07, .12): i = int(k * SR); s[i:i + 600] += bp(nz(600 / SR), 800, 4000) * np.exp(-np.arange(600) / 120) * .5
    return norm(att(s, .001), a)
def s_scramble(d=.7, a=.22, gap=.055, lo=900, hi=4500):   # 발톱 '타닥타닥 / 득득득'
    o = np.zeros(int(d * SR)); t0 = 0
    while t0 < d - .05:
        x = tt(.035); i = int(t0 * SR); c = bp(nz(.035), lo, hi) * np.exp(-x * 120) * (.6 + .4 * rng.random()); o[i:i + len(c)] += c[:len(o) - i]; t0 += gap + rng.random() * gap * .5
    env = np.minimum(1, tt(d) / .08) * np.minimum(1, (d - tt(d)) / .1)
    return norm(o * env, a)
def s_hop(a=.3):                               # '폴짝'
    x = tt(.16); f = 330 + 500 * (x / .16) ** .7; return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / .16) ** .8, a)
def s_step(a=.16):                             # 부드러운 발소리
    x = tt(.07); return norm(bp(nz(.07), 200, 1800) * np.exp(-x * 60) + np.sin(2 * np.pi * 140 * x) * np.exp(-x * 50) * .6, a)
def s_crickets(d, a=.05):                       # 귀뚜라미 두 마리
    o = np.zeros(int(d * SR))
    for f, per, off in ((4350, .78, .15), (4900, 1.05, .55)):
        t0 = off
        while t0 < d - .2:
            for p in range(3):
                x = tt(.028); i = int((t0 + p * .045) * SR); c = np.sin(2 * np.pi * f * x) * np.sin(np.pi * x / .028) ** 2
                o[i:i + len(c)] += c[:len(o) - i] * (1 if f < 4500 else .7)
            t0 += per * (.9 + .2 * rng.random())
    return o / (np.abs(o).max() + 1e-9) * a
def s_pop(a=.3):                               # 말풍선 '뽁'
    x = tt(.09); f = 380 + 900 * (x / .09) ** .5; s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 38)
    return norm(att(s, .0015), a)
def s_ding(a=.22, f0=1975):                     # 반짝 '띠링'
    x = tt(.45); s = (np.sin(2 * np.pi * f0 * x) + .5 * np.sin(2 * np.pi * f0 * 1.5 * x) * np.exp(-x * 6) + .25 * np.sin(2 * np.pi * f0 * 2.76 * x) * np.exp(-x * 14)) * np.exp(-x * 7)
    return norm(att(s, .002), a)
def s_sigh(a=.3, d=1.0):                       # '하아…' 한숨(숨소리)
    x = tt(d); n = nz(d); env = np.minimum(1, x / .12) * np.exp(-np.maximum(0, x - .15) * 3.2) * np.minimum(1, (d - x) / .1)
    s = bp(n, 250, 1400) * .9 + bp(n, 1400, 3200) * .35
    return norm(s * env * (1 - .25 * x / d), a)
def s_drag(d=2.0, a=.28):                      # 의자 끌리는 '드르륵'
    o = np.zeros(int(d * SR)); t0 = 0
    while t0 < d - .03:
        x = tt(.03); i = int(t0 * SR); c = (bp(nz(.03), 180, 1400) + .5 * np.sin(2 * np.pi * (120 + 40 * rng.random()) * x)) * np.exp(-x * 90); o[i:i + len(c)] += c[:len(o) - i]; t0 += .028 + rng.random() * .018
    y = tt(d); env = np.minimum(1, y / .08) * np.minimum(1, (d - y) / .12) * (.75 + .25 * np.sin(2 * np.pi * 1.7 * y))
    return norm(o * env + bp(nz(d), 80, 400) * env * .5, a)

def s_climb(d=1.3, a=.3):                      # 기어오르는 '박박박' — 발톱 소리가 점점 빠르고 높아짐
    o = np.zeros(int(d * SR)); t0 = 0
    while t0 < d - .04:
        u = t0 / d; x = tt(.04); i = int(t0 * SR); c = bp(nz(.04), 700 + 1500 * u, 3500 + 2500 * u) * np.exp(-x * 100) * (.7 + .3 * u)
        o[i:i + len(c)] += c[:len(o) - i]; t0 += .085 - .04 * u + rng.random() * .015
    return norm(o, a)

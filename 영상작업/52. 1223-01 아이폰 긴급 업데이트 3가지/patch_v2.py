import re
p="cuts_1223.py"; s=open(p,encoding="utf-8").read()
a=s.index("BURST = 1.0"); b=s.index(' dict(id="n1", at=3.0')
s=s[:a]+'''BURST = 29 / 30             # 유리가 터지는 순간(손이 카메라로 덮침)
TUGS = [.10, .40]           # 해커가 목도리를 당기는 순간
DRAGS = [1.84, 2.2, 2.55]    # 바닥에서 홱 끌려가는 순간
# 훅 컷: z = 확대(처음, 끝), dy = 그림을 내리는 양(px, 위쪽은 속보 띠가 가림), c = 확대 중심, sp = 재생 속도, punch = 컷 시작 때 확 당겨지는 양
CUTS = [
 dict(id="h1", at=0, file="k1v1_01", img="k1", z=(1.05, 1.12), dy=0, c=(.45, .5), punch=.0),
 dict(id="h2", at=.6, file="k2v1_01", img="k2", z=(1.04, 1.22), dy=130, c=(.5, .4), punch=.16),
 dict(id="h3", at=29 / 30, file="k3v1_01", img="k3", z=(1.02, 1.10), dy=130, c=(.5, .5), punch=.22),
 dict(id="h4", at=1.8, file="k4v1_01", img="k4", z=(1.30, 1.04), dy=-20, c=(.42, .62), punch=.10),
'''+s[b:]
open(p,"w",encoding="utf-8").write(s)
p="build_1223.py"; s=open(p,encoding="utf-8").read()
def rep(a,b,n=1):
    global s; assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
rep("import CUTS, ICONS, FOLEY, BURST, TUGS, HITS ","import CUTS, ICONS, FOLEY, BURST, TUGS, DRAGS ")
a=s.index("# ───────── 유리 파편"); b=s.index("# ───────── 클립 읽기"); s=s[:a]+s[b:]
rep("q = k / FPS * 16; i","q = k / FPS * 16 * c.get('sp', 1); i"); rep("fast = i >= len(mv)","fast = c.get('sp', 1) != 1 or i >= len(mv)")
a=s.index("def shake_at(t):"); b=s.index("_vg = None")
s=s[:a]+'''def jerks(t):                                    # 끌려가는 정도 0~1: 홱, 홱, 홱
    return sum(ease((t - q) / .13) for q in DRAGS) / len(DRAGS)
def hook_view(im, c, dt, dur, t):
    """훅 화면: 계속 거칠게 흔들리고(손으로 든 카메라), 당길 때마다·유리가 터질 때 크게 튐"""
    S = lambda f, p: math.sin(2 * math.pi * f * t + p)
    x = 9 * S(5.3, 0) + 7 * S(8.7, 1.3) + 4 * S(12.1, 2); y = 9 * S(6.1, .7) + 7 * S(9.3, 2.1) + 4 * S(11.3, .4); r = .45 * S(4.7, 1) + .3 * S(7.9, 0); z = 0
    for t0, a, d in [(BURST, 72, 5)] + [(q, 34, 9) for q in TUGS] + [(q, 36, 8) for q in DRAGS]:
        if t >= t0 - 1e-6: u = t - t0; k = a * math.exp(-u * d); x += k * math.cos(u * 74); y += k * math.sin(u * 61 + .8); r += k / 26 * math.cos(u * 57); z += a / 700 * math.exp(-u * d)
    a, b = c["z"]; p = jerks(t) if c["id"] == "h4" else ease(dt / dur) if c["id"] != "h2" else min(1, dt / dur)
    z += a + (b - a) * p + c["punch"] * math.exp(-dt * 11) + .035
    w = math.radians(r); co, si = math.cos(w) / z, math.sin(w) / z; cx, cy = c["c"][0] * W, c["c"][1] * H; ox, oy = cx + x, cy + y + c["dy"]
    return im.transform((W, H), Image.AFFINE, (co, si, cx - co * ox - si * oy, -si, co, cy + si * ox - co * oy), Image.BICUBIC, fillcolor=(2, 0, 1))
def view(im, c, dt, dur, t):
    if c["id"][0] == "h": return hook_view(im, c, dt, dur, t)
    a, b = c.get("z", (1.0, 1.04)); z = a + (b - a) * ease(dt / dur) + c.get("punch", .05) * math.exp(-dt * 9)
    if t < HOOK + .2: z += .03
    w, h = W / z, H / z; cx, cy = c.get("c", (.5, .5)); x = min(max(cx * W - w / 2, 0), W - w); y = min(max(cy * H - h / 2, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))

'''+s[b:]
a=s.index('        v = Image.new("RGBA", (W, H), (190, 0, 0, 255))'); b=s.index('    if seg == "news":\n        b = band(')
s=s[:a]+'''        ph = 2 * math.pi * 1.25 * t                                                # 경고등이 도는 느낌: 초당 1.25번, 부드러운 밝기 변화만(번쩍임 아님)
        g = np.linspace(-1, 1, W // 8)[None, :]; sw = np.exp(-((g - 1.5 * math.sin(ph)) / .75) ** 2) * (.55 + .45 * math.cos(ph)); vg = np.asarray(vignette().resize((W // 8, H // 8))).astype(float) / 255
        al = Image.fromarray(np.clip((vg * .42 + sw * .20 * (.35 + vg)) * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        v = Image.new("RGBA", (W, H), (205, 0, 6, 255)); v.putalpha(al); fr.alpha_composite(v)
        k = round((t - BURST) * FPS)
        if k in (0, 1): fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, (185, 60)[k])))       # 흰빛은 딱 2프레임, 한 번만
        fr.alpha_composite(band("SECURITY ALERT", (226, 20, 24)), (0, 0))
'''+s[b:]
rep('m = l["start"] + l["dur"] * l["split"]\n        if len(cs) > 1:','m = l["start"] + l["dur"] * l["split"] if j else BURST          # 훅은 컷이 바뀌는 순간 자막도 바뀜\n        if len(cs) > 1:')
rep('    for j, l in enumerate(L):\n        a = max(0, l["start"] - .06) if j else 0; e = L[j + 1]["start"] - .06 if j + 1 < len(L) else TOTAL + 1',
    '    for j, l in enumerate(L):\n        a = max(0, l["start"] - .06) if j else 0; e = L[j + 1]["start"] - .06 if j + 1 < len(L) else TOTAL + 1\n        if j == 0: e = ST[3]\n        if j == 1: a = ST[3]')
rep('''        hk = l["seg"] == "hook"; im = capimg(tx, HOOKSZ[j][0 if t < m or len(cs) < 2 else 1]) if hk else capimg(tx, 74)
''','''        hk = l["seg"] == "hook"; sz, px, py, wr = HOOKCAP[(j, 0 if t < m or len(cs) < 2 else 1)] if hk else (74, W / 2, CAP_Y, 0); im = capimg(tx, sz, wr)
''')
rep("ease((t - a) / .1))), W / 2, CAP_Y,","ease((t - a) / .1))), px, py,")
rep('HOOKSZ = {0: (124, 146), 1: (116,)}','HOOKCAP = {(0, 0): (108, 540, 1455, 985), (0, 1): (134, 735, 1440, 300), (1, 0): (116, 540, 1575, 985)}    # 훅 자막: 크기, 가운데 x, y, 줄바꿈 폭(얼굴·눈·발톱을 피한 자리)')
rep("def capimg(txt, size):","def capimg(txt, size, wrap=0):"); rep("985 if size > 100 else 880)","wrap or 880)")
a=s.index("def hook_sound():"); b=s.index("def rs24(")
s=s[:a]+'''def hook_sound():
    """훅 소리(나레이션 rms .11 기준 절대 크기): 불길한 저음 + 사이렌(-10dB) + 빨라지는 심장 + 휙 + 유리·쿵 + 바닥 긁기, 3초 직전에 뚝"""
    r = np.random.default_rng(1223); n = int((HOOK + .1) * SR); o = np.zeros(n); t = np.arange(n) / SR
    def add(q, s, a=1.): i = int(q * SR); s = s[:n - i]; o[i:i + len(s)] += s * a
    X = lambda d: np.arange(int(d * SR)) / SR
    def bp(x, lo, hi): F_ = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F_[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F_, len(x))
    nz = lambda d: r.standard_normal(int(d * SR)); nm = lambda x: x / (np.abs(x).max() + 1e-9); gl = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR); rm = lambda x: x / np.sqrt(np.mean(x ** 2))
    def heart(a): x = X(.22); return nm(gl(75 * np.exp(-x * 20) + 52) * np.exp(-x * 17) * np.minimum(1, x / .004) + .35 * gl(150 * np.exp(-x * 25) + 105) * np.exp(-x * 26)) * a
    def boom(): x = X(1.0); return nm(np.tanh(2.4 * gl(130 * np.exp(-x * 7) + 40) * np.exp(-x * 4.5)) + bp(nz(1.0), 40, 600) * np.exp(-x * 12) * .6)
    def glass():
        d = 1.0; x = X(d); s = nm(bp(nz(d), 1800, 15000) * np.exp(-x * 20) * 1.4 + bp(nz(d), 3500, 12000) * np.exp(-x * 7) * .25)
        for _ in range(60):
            t0 = r.exponential(.17); L_ = .14
            if t0 > d - L_: continue
            y = X(L_); f = r.uniform(2600, 8800); q = (np.sin(2 * np.pi * f * y) + .6 * np.sin(2 * np.pi * f * 1.47 * y)) * np.exp(-y * r.uniform(28, 65)); i = int(t0 * SR); s[i:i + len(q)] += q * r.uniform(.05, .22) * math.exp(-t0 * 2.4)
        return nm(s)
    # 저음: 반음 부딪히는 낮은 소리, 점점 커짐
    dr = np.tanh(1.6 * (np.sin(2 * np.pi * 49 * t) + .8 * np.sin(2 * np.pi * 51.9 * t) + .5 * np.sin(2 * np.pi * 98 * t) + .45 * np.sin(2 * np.pi * 103.8 * t) + .22 * np.sin(2 * np.pi * 147 * t)))
    add(0, rm(dr) * (.65 + .5 * t / HOOK), .062)
    # 사이렌: 0.8초마다 오르내림
    f = 620 + 430 * (.5 - .5 * np.cos(2 * np.pi * t / .8)); ph = 2 * np.pi * np.cumsum(f) / SR; add(0, rm(np.sin(ph) + .38 * np.sin(2 * ph) + .22 * np.sin(3 * ph)), .11 * 10 ** (-10 / 20))
    q = 0.02; gap = .50
    while q < 2.85: add(q, heart(.34)); add(q + min(.15, gap * .38), heart(.22)); q += gap; gap = max(.24, gap * .87)
    for q in TUGS + DRAGS:
        x = X(.2); add(max(0, q - .03), nm(bp(nz(.2), 500, 5000) * np.sin(np.pi * x / .2) ** 1.6), .22)
        x = X(.16); add(q, nm(gl(120 * np.exp(-x * 18) + 60) * np.exp(-x * 20)), .20)
    x = X(.2); add(BURST - .2, nm(bp(nz(.2), 800, 7000)) * (x / .2) ** 2.5, .25)
    add(BURST, glass(), .52); add(BURST, boom(), .62)
    # 바닥 긁는 소리: 끌려갈 때마다 세짐
    d = .97; x = X(d); e = .35 + sum(np.where(x + 2 >= q, np.exp(-(x + 2 - q) * 7), 0) for q in DRAGS); s = bp(nz(d), 900, 4200) * (.55 + .45 * np.sign(np.sin(2 * np.pi * (46 * x + 2 * np.sin(x * 21))))) + .5 * bp(nz(d), 2400, 3000)
    add(2.0, rm(np.convolve(s * e, np.ones(4) / 4, "same") * np.minimum(1, x / .02)), .042)
    i = int((HOOK - .035) * SR); k = int(.012 * SR); o[i:i + k] *= np.linspace(1, 0, k); o[i + k:] = 0
    return o
'''+s[b:]
a=s.index("    hk = hook_sound(); env"); b=s.index("    x = np.arange(int(.5 * SR)) / SR; add(fxs, HOOK - .02")
s=s[:a]+'''    hk = hook_sound(); env = np.convolve(np.abs(vo[:len(hk)]), np.ones(2400) / 2400, "same"); duck = 1 - .30 * np.clip(env / .06, 0, 1); b = int(BURST * SR); duck[b:b + int(.09 * SR)] = 1.0; duck = np.convolve(np.pad(duck, 240, "edge"), np.ones(481) / 481, "valid")
    add(fxs, 0, hk * duck); sf.write(os.path.join(WORK, "hook_fx.wav"), hk * duck, SR)
'''+s[b:]
a=s.index('    out = os.path.join(FIN, os.environ'); b=s.index('if __name__ == "__main__":')
s=s[:a]+'''    out = os.path.join(FIN, os.environ.get("OUT", f"{EP}_final_v2.mp4")); old = dec(os.path.join(FIN, "이전_v1", f"{EP}_final.mp4")); p, q = int(3.5 * SR), int((TOTAL - 1) * SR); g = 0.
    for _ in range(5):                                # 본편(3.5초 뒤) 소리 크기를 v1과 똑같이 맞춤
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={g:.3f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=60,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out], check=True)
        e = 20 * math.log10(rms(old[p:q]) / rms(dec(out)[p:q]))
        if abs(e) < .03: break
        g += e
    I, P = measure(out); now = dec(out); print("본편 소리 v1과 상관", round(float(np.corrcoef(old[p:q], now[p:q])[0, 1]), 4), "크기 차이 dB", round(e, 3))
    print(f"길이 {TOTAL:.2f}초 / 음량 {I:.1f} LUFS / 최대 {P:.1f} dBTP / {os.path.getsize(out) / 1e6:.1f}MB"); print("done", out)

'''+s[b:]
open(p,"w",encoding="utf-8").write(s)

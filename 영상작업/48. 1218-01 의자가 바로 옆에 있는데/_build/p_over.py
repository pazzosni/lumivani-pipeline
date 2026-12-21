TAGS = [(tag(f"Attempt {n}"), c) for n, c in ((1, "a2"), (2, "a4"), (3, "x4"))]   # (글자, 클립)
TAG_Y, TAG_X = 250, 40                     # 위쪽 안전 영역 왼쪽(가운데는 냉장고 위 빨간 통을 가림)

RED = (226, 54, 44)
# (클립, 원본 시작 초, 원본 끝 초, 칸 크기, 꼬리 끝, 칸 가운데, 내용) — 위치는 _build/geo 프레임에서 잰 값(1080 기준), 꼬리는 구석 의자 등받이 위
BUBBLES = __BUBBLES__
BUB = []
for c, a, b, sz, tip, cen, cont in BUBBLES:
    im, tipl, _ = bubble(sz[0], sz[1], tip, cen[0], cen[1], cont); BUB.append((T(c, a), T(c, b), im, tipl, tip))

def bub_draw(out, im, tipl, tip, t, t0, t1):
    if not (t0 <= t <= t1): return
    u = (t - t0) / .2; v = (t1 - t) / .14
    if u < .65: k = .5 + .58 * ease(u / .65)              # 뽁: 작게 → 살짝 커졌다 → 제자리
    elif u < 1: k = 1.08 - .08 * ease((u - .65) / .35)
    else: k = 1
    a = min(1, ease(u * 1.6), ease(v))
    if v < 1: k *= .9 + .1 * ease(v)
    if k != 1: im2 = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)
    else: im2 = im
    if a < 1: im2 = im2.copy(); im2.putalpha(im2.getchannel("A").point(lambda q: int(q * a)))
    out.alpha_composite(im2, (int(round(tip[0] - tipl[0] * k)), int(round(tip[1] - tipl[1] * k))))

# ---- c1: 구석 의자 테두리가 '빛남' — 두꺼운 밝은 노란 선(10px) + 반경 ~40px 주황·노란 빛 번짐 (_build/glow3.py → glow_c1.png)
# 깜빡: 켜짐 100% ↔ 꺼짐 10%, 5번. c1 재생 중(의자는 c1 내내 제자리)
GLOW_T0, GLOW_PER, GLOW_ON, GLOW_N = .05, .4, .26, 4     # c1 시작부터 영상 초
GLOW_XY = (0, 784)                                       # glow_c1.png 왼쪽 위(glow3.py 출력 bbox)
HERE_XY = (165, 800)                                     # "HERE!" — 의자 등받이 바로 위
GLOW = Image.open(os.path.join(WORK, "glow_c1.png")).convert("RGBA")
def glow_alpha(u):                                       # u = c1 시작부터 초
    if u < GLOW_T0 or u > GLOW_T0 + GLOW_PER * GLOW_N: return 0.0
    k, r = divmod(u - GLOW_T0, GLOW_PER)
    if r < GLOW_ON: return min(1.0, .1 + .9 * min(r / .05, (GLOW_ON - r) / .05, 1))
    last = k >= GLOW_N - 1
    return 0.0 if last else .1
def here_text():
    s = 2; f = ImageFont.truetype(FXB, 66 * s); txt = "HERE!"; w = int(f.getlength(txt) + 40 * s); h = 104 * s
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), txt, font=f, fill=(255, 222, 40, 255), anchor="mm", stroke_width=8 * s, stroke_fill=(60, 32, 0, 255))
    return im.resize((w // s, h // s), Image.LANCZOS)
HERE_TXT = here_text()

BANI = __BANI__                                          # c2: 바니 말풍선 (클립, 시작, 끝, 크기, 꼬리 끝, 칸 가운데)
_im, _tl, _ = bubble(BANI[3][0], BANI[3][1], BANI[4], BANI[5][0], BANI[5][1], words(["Ugh...", "just use", ("THIS.", RED)], 47))
BANI_IMG = (_im, _tl, BANI[4])

# 마지막 1초 "..." (냉장고 흰 면 위라 진한 점 + 흰 테두리)
DOT_X, DOT_Y, DOT_GAP = __DOT__
def dot():
    s = 3; r = 10 * s; im = Image.new("RGBA", (2 * r + 8 * s, 2 * r + 8 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = im.width / 2
    d.ellipse((c - r - 3 * s, c - r - 3 * s, c + r + 3 * s, c + r + 3 * s), fill=(255, 255, 255, 230)); d.ellipse((c - r, c - r, c + r, c + r), fill=(44, 44, 50, 255))
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)
DOT = dot()

def put(out, im, cx, cy, a=1.0):
    if a <= .004: return
    if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    out.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))


# v7: 바니가 의자로 통을 꺼내는 동안(c3 시작 ~ c4 끝) 누운 루미 머리 위 "!" — 루미 머리는 c3·c4 내내 거의 제자리(1080 기준 머리 꼭대기 y≈1370)
EXCL_XY = (255, 1215)
def excl():
    s = 3; f = ImageFont.truetype(FXB, 230 * s); w, h = 190 * s, 300 * s
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), "!", font=f, fill=(255, 214, 30, 255), anchor="mm", stroke_width=11 * s, stroke_fill=(214, 40, 34, 255))
    d2 = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(d2).text((w / 2, h / 2), "!", font=f, fill=(0, 0, 0, 0), anchor="mm", stroke_width=15 * s, stroke_fill=(255, 255, 255, 255))
    d2.alpha_composite(im); return d2.resize((w // s, h // s), Image.LANCZOS)
EXCL = excl()
def excl_draw(out, t):
    t0, t1 = ST["c3"] + .1, END("c4") - .08
    if not (t0 <= t <= t1): return
    u = (t - t0) / .22; v = (t1 - t) / .12
    k = .4 + .8 * ease(u / .6) if u < .6 else (1.2 - .2 * ease((u - .6) / .4) if u < 1 else 1)
    k *= 1 + .04 * math.sin((t - t0) * 7)                  # 살짝 두근두근
    im = EXCL.resize((max(1, int(EXCL.width * k)), max(1, int(EXCL.height * k))), Image.BILINEAR)
    put(out, im, EXCL_XY[0], EXCL_XY[1] - 10 * ease(min(u, 1)), min(1, ease(u * 2), ease(v)))

def overlay(fr, t):
    out = fr.convert("RGBA")
    for im, c in TAGS:
        t0, t1 = ST[c] + .12, END(c) - .05
        if t0 <= t <= t1: put(out, im, TAG_X + im.width / 2, TAG_Y + 14 * (1 - ease((t - t0) / .2)), min(ease((t - t0) / .15), ease((t1 - t) / .15)))
    for t0, t1, im, tipl, tip in BUB: bub_draw(out, im, tipl, tip, t, t0, t1)
    if ST["c1"] <= t < END("c1"):
        al = glow_alpha(t - ST["c1"])
        if al > 0:
            g = GLOW.copy(); g.putalpha(g.getchannel("A").point(lambda v: int(v * al))); out.alpha_composite(g, GLOW_XY)
            put(out, HERE_TXT, HERE_XY[0], HERE_XY[1], al)
    excl_draw(out, t)
    bub_draw(out, *BANI_IMG, t, T(BANI[0], BANI[1]), T(BANI[0], BANI[2]))
    d0 = TOTAL - .85
    for i in range(3):
        ti = d0 + .05 + i * .18
        if t >= ti: put(out, DOT, DOT_X + i * DOT_GAP, DOT_Y - 6 * (1 - ease((t - ti) / .12)), ease((t - ti) / .1))
    return out.convert("RGB")

# ---------------------------------------------------------------- 3) 효과음

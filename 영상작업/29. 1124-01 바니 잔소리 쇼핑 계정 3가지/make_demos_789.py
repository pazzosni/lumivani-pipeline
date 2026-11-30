# -*- coding: utf-8 -*-
"""make_demos_789.py — 예시 영상이 없던 기법 3개 (2026-11-24)
  demo7 : 반복 재생(루프) — 마지막 말 "Skip one, and..."이 첫 장면 "someone is shopping with your account"로 이어짐 (두 번 돌려 보여 줌)
  demo8 : 고양이 미니 드라마 — EP.1 사건(Seedance d6) → 3분 뒤 → 되찾기 → 새 문자 + TO BE CONTINUED
  demo9 : 도둑 시점 — 도둑(코드로 그린 연기 얼굴, 낮은 남자 목소리)이 자랑 → 바니가 막을 때마다 작아짐 → 사라짐
그림: 22번 편(1112-01) 그림 재사용 / 공용 함수는 make_demos.py
사용법: python3 make_demos_789.py [demo7 demo8 demo9]
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_demos as M
from make_demos import W, H, SR, FPS, YELLOW, RED, GREEN, TEAL, ease, pop, cam, kinetic, bubble, tag, flash, sfx, mix, encode, say, BGM
import soundfile as sf

def img(n): return M.load(os.path.join(M.P22, f"1112-01_{n}.jpg"))
def tint(fr, col, a):
    if a <= 0: return fr
    return Image.blend(fr.convert("RGB"), Image.new("RGB", (W, H), col), min(1, a)).convert("RGBA")
def sepia(fr):
    g = np.asarray(fr.convert("L"), np.float32)[..., None] * np.array([1.0, 0.86, 0.62], np.float32)
    return Image.fromarray(g.clip(0, 255).astype(np.uint8)).convert("RGBA")
def dur(s): return len(s) / SR

def shots_draw(t, shots):
    """shots: [(시작, 끝, 그림, z0, z1, cx, cy)] — 시작 0.1초 동안 확대 튐"""
    for s in shots:
        if s[0] <= t < s[1] or s is shots[-1]:
            a, b, n, z0, z1, cx, cy = s; u = (t - a) / max(0.1, b - a)
            z = (z0 + (z1 - z0) * ease(u)) * (1 + 0.06 * max(0, 1 - (t - a) / 0.1))
            return cam(img(n) if isinstance(n, str) else n, z, cx, cy).convert("RGBA")

# ================================================================ demo7 반복 재생(루프)
def demo7():
    L = [("Someone is shopping with *your account.*", ["hcu", "hcub"]),
         ("Turn on *two-step login.*", ["s1a", "s1b"]),
         ("A *different password* for every store.", ["s2a", "s2b"]),
         ("Don't tap *deal links.* Type the address.", ["s3a", "s3b"]),
         ("Skip one, and...", ["e1", "e1"])]
    voiced = []; t = 0.12
    for i, (txt, ims) in enumerate(L):
        s = say(txt, f"d7_l{i}"); voiced.append((t, txt, s, ims)); t += dur(s) + (0.12 if i < len(L) - 1 else 0.05)
    T = t                                                   # 한 바퀴 길이 — 끝나는 순간 첫 장면으로
    shots = []
    for i, (t0, txt, s, ims) in enumerate(voiced):
        a = 0 if i == 0 else t0 - 0.06; b = (voiced[i + 1][0] - 0.06) if i + 1 < len(voiced) else T; m = (a + b) / 2
        if ims[0] == "e1": shots.append((a, b, "e1", 1.0, 1.25, 0.62, 0.42))
        else: shots += [(a, m, ims[0], 1.0, 1.06, 0.5, 0.45), (m, b, ims[1], 1.22, 1.3, 0.55, 0.42)]
    total = T * 2
    def draw(tt):
        t = tt % T; fr = shots_draw(t, shots)
        if t > T - 0.5: fr = tint(fr, (190, 30, 25), 0.38 * ease((t - (T - 0.5)) / 0.5))     # 끝: 방이 빨갛게 → 첫 장면(빨간 방)으로 그대로 이어짐
        for i, (t0, txt, s, _) in enumerate(voiced):
            end = min(t0 + dur(s) + 0.3, voiced[i + 1][0] - 0.02) if i + 1 < len(voiced) else T
            if t0 <= t < end: kinetic(fr, txt, t - t0, dur(s), y=1300)
        if 1 <= tt / T and t < 1.4:                         # 두 번째 바퀴: 이어지는 지점 표시(예시용 — 실제 편에는 없음)
            tag(fr, "LOOP: BACK TO THE START", W / 2, 260, (20, 20, 20), size=50, sc=0.5 + 0.5 * pop(t / 0.3))
        return fr
    ev = []
    for k in range(2):
        o = k * T
        ev += [(o + t0, s, 1.0) for (t0, _, s, _) in voiced] + [(o + sh[0], sfx("whoosh"), 0.3) for sh in shots[1:]]
    encode("demo7_반복재생_루프", total, draw, mix(total, ev), BGM)

# ================================================================ demo8 고양이 미니 드라마
def demo8():
    rd = M.ClipReader(os.path.join(M.SDIR, "d6_돌진훅_seedance.mp4"))
    n1 = say("He took *the bait.*", "d8_n1")
    n2 = say("Orders he *never made.*", "d8_n2")
    n3 = say("Two-step login. New passwords. *No links.*", "d8_n3")
    n4 = say("Wait... *who sent that?*", "d8_n4")
    A_END = 5.0; CARD = (A_END, A_END + 1.0)                # 1막 Seedance / "3 MINUTES LATER" 카드
    B0 = CARD[1]; tn2 = B0 + 0.9; B_END = tn2 + dur(n2) + 0.5
    C0 = B_END; tn3 = C0 + 0.1; C_END = max(C0 + 3.0, tn3 + dur(n3) + 0.2)
    D0 = C_END; T_BUZZ = D0 + 1.5; tn4 = T_BUZZ + 0.6; T_FRZ = tn4 + dur(n4) + 0.2; total = T_FRZ + 2.6
    mont = [(C0, "s1b", "TWO-STEP: ON"), (C0 + (C_END - C0) / 3, "s2b", "NEW PASSWORDS"), (C0 + 2 * (C_END - C0) / 3, "s3b", "NO MORE LINKS")]
    frz = {}
    def draw(t):
        if t < A_END:                                       # 1막: 할인 봉투를 누르는 순간 바늘에 걸림(Seedance)
            fr, _ = rd.get(int(t * FPS)); fr = fr.copy().convert("RGBA")
            if 0.1 <= t < 1.1: bubble(fr, "90% off? Tap it!", t - 0.1, x=60, y=230)
            if 3.6 <= t: kinetic(fr, "He took *the bait.*", t - 3.6, dur(n1), y=1300)
        elif t < CARD[1]:                                   # 시간 점프 카드
            fr = Image.new("RGBA", (W, H), (12, 12, 14, 255)); kinetic(fr, "*3 MINUTES* LATER...", t - CARD[0], 0.5, y=H / 2, size=100)
        elif t < B_END:                                     # 2막: 모르는 주문이 쏟아짐
            u = t - B0; fr = cam(img("hcu" if u < 0.9 else "hcub"), 1.0 + 0.1 * ease(u / 3) + (0.15 if 0.9 <= u < 1.0 else 0), 0.55, 0.45).convert("RGBA")
            for k in range(3):
                s0 = 0.25 + k * 0.4
                if u >= s0: tag(fr, "ORDER PLACED", W * 0.5 + (k - 1) * 40, 300 + k * 135, RED, size=60, rot=(-6, 4, -2)[k], sc=0.5 + 0.5 * pop((u - s0) / 0.3))
            if t >= tn2: kinetic(fr, "Orders he *never made.*", t - tn2, dur(n2), y=1300)
        elif t < C_END:                                     # 3막: 빠르게 되찾기(1초씩)
            i = max(k for k in range(3) if mont[k][0] <= t); s0, n, lab = mont[i]; u = t - s0
            fr = cam(img(n), 1.15 + 0.05 * u + 0.08 * max(0, 1 - u / 0.1), 0.55, 0.45).convert("RGBA")
            tag(fr, lab, W / 2, 330, GREEN, size=72, sc=0.5 + 0.5 * pop(u / 0.3))
            if t >= tn3: kinetic(fr, "Two-step login. New passwords. *No links.*", t - tn3, dur(n3), y=1300)
        else:                                               # 4막: 안심 → 새 문자 → 멈춤 + TO BE CONTINUED
            tc = min(t, T_FRZ); u = tc - D0
            fr = cam(img("e1"), 1.0 + 0.12 * ease(u / 4) + (0.25 * ease((tc - T_BUZZ) / 0.25) if tc >= T_BUZZ else 0), 0.62, 0.42).convert("RGBA")
            if tc < T_BUZZ: bubble(fr, "Phew. Safe.", u, x=60, y=230)
            if tc >= T_BUZZ:
                fr = tint(fr, (200, 20, 20), 0.18 * (0.5 + 0.5 * math.sin((tc - T_BUZZ) * 12)))
                dx = 8 * math.sin(tc * 70) * max(0, 1 - (tc - T_BUZZ) / 0.5)
                tag(fr, "NEW MESSAGE", W / 2 + dx, 330, RED, size=76, sc=0.5 + 0.5 * pop((tc - T_BUZZ) / 0.3))
            if tn4 <= t < T_FRZ + 0.3: kinetic(fr, "Wait... *who sent that?*", t - tn4, dur(n4), y=1300)
            if t >= T_FRZ:
                if "f" not in frz: frz["f"] = sepia(fr)
                fr = frz["f"].copy(); k = t - T_FRZ
                tag(fr, "TO BE CONTINUED...", W / 2, 1520, (30, 30, 30), size=80, sc=0.5 + 0.5 * pop(k / 0.3))
                if k > 0.8: tag(fr, "EP.2 TOMORROW", W / 2, 1680, TEAL, size=56, sc=0.5 + 0.5 * pop((k - 0.8) / 0.3))
        if t < A_END + 0.0: tag(fr, "EP.1", 120, 120, (20, 20, 20), size=50)
        return fr
    ev = [(3.6, n1, 1.0), (1.0, M.sfx2("rush"), 1.0), (2.7, M.sfx2("bubble"), 0.8), (3.75, M.sfx2("reel"), 1.0), (CARD[0], sfx("tick"), 1.0),
          (B0, sfx("hit"), 0.8)] + [(B0 + 0.25 + k * 0.4, sfx("pop"), 0.8) for k in range(3)] + [(tn2, n2, 1.0), (tn3, n3, 1.0)] + \
         [(m[0], sfx("whoosh"), 0.5) for m in mont] + [(m[0] + 0.2, sfx("ding"), 0.4) for m in mont] + \
         [(T_BUZZ, sfx("buzz"), 1.0), (T_BUZZ + 0.25, sfx("buzz"), 0.8), (tn4, n4, 1.0), (T_FRZ, sfx("hit"), 0.9)]
    encode("demo8_고양이미니드라마", total, draw, mix(total, ev), BGM)

# ================================================================ demo9 도둑 시점
_k = None
def say_thief(text, name):
    """도둑 목소리: Kokoro am_michael을 조금 빠르게 만든 뒤 2반음 낮춤(→ 속도 약 0.95)"""
    p = os.path.join(M.WORK, f"{name}.wav")
    if not os.path.exists(p):
        global _k
        from kokoro_onnx import Kokoro
        from scipy.signal import resample
        if _k is None: _k = Kokoro(os.path.join(M.UP, "kokoro", "kokoro-v1.0.onnx"), os.path.join(M.UP, "kokoro", "voices-v1.0.bin"))
        s, sr = _k.create(text.replace("*", ""), voice="am_michael", speed=1.07, lang="en-us")
        s = resample(s, int(len(s) * 2 ** (2 / 12))).astype(np.float32); sf.write(p, s, sr)
    s, sr = sf.read(p, dtype="float32"); idx = np.where(np.abs(s) > 0.01)[0]; return s[max(0, idx[0] - 600): idx[-1] + 1500]

_face = None
def thief_face():
    """검은 연기 덩어리 + 빨간 눈 + 비웃는 입 (코드로 그림)"""
    global _face
    if _face: return _face
    S = 460; rng = np.random.default_rng(11)
    sm = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(sm)
    for _ in range(26):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0, 120); rr = rng.uniform(55, 105)
        x, y = S / 2 + r * math.cos(a), S / 2 + r * math.sin(a) * 0.85
        c = int(rng.uniform(14, 40)); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(c, c - 4 if c > 4 else 0, c + 8, 235))
    sm = sm.filter(ImageFilter.GaussianBlur(9))
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    for ex in (-70, 70):
        g.ellipse((S / 2 + ex - 48, S / 2 - 60, S / 2 + ex + 48, S / 2 + 4), fill=(255, 30, 20, 200))
    sm.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(sm)
    for ex, sgn in ((-70, 1), (70, -1)):
        d.polygon([(S / 2 + ex - 40, S / 2 - 40 - 12 * sgn), (S / 2 + ex + 40, S / 2 - 40 + 12 * sgn), (S / 2 + ex + 30 * sgn, S / 2 - 6), (S / 2 + ex - 30 * sgn, S / 2 - 6)], fill=(255, 45, 35, 255))
        d.ellipse((S / 2 + ex - 10, S / 2 - 34, S / 2 + ex + 10, S / 2 - 16), fill=(255, 220, 200, 255))
        d.line([(S / 2 + ex - 46 * sgn, S / 2 - 74), (S / 2 + ex + 40 * sgn, S / 2 - 52)], fill=(5, 5, 8, 255), width=16)
    d.arc((S / 2 - 80, S / 2 - 10, S / 2 + 80, S / 2 + 90), 15, 165, fill=(255, 45, 35, 255), width=10)
    for k in range(5):
        x = S / 2 - 56 + k * 28; d.polygon([(x - 9, S / 2 + 68 - 3 * abs(k - 2)), (x + 9, S / 2 + 68 - 3 * abs(k - 2)), (x, S / 2 + 50)], fill=(255, 230, 220, 255))
    _face = sm; return sm

def put_thief(fr, t, sc, talking=False, shake=0.0, fade=0.0, cx=W * 0.74, cy=H * 0.17):
    f = thief_face(); s = sc * (1 + (0.04 * math.sin(t * 22) if talking else 0)) * (1 + 0.6 * fade)
    im = f.resize((max(2, int(f.width * s)), max(2, int(f.height * s))), Image.LANCZOS)
    if fade > 0:
        im = im.filter(ImageFilter.GaussianBlur(20 * fade)); im.putalpha(im.getchannel("A").point(lambda v: int(v * (1 - fade))))
    x = cx + 22 * shake * math.sin(t * 80); y = cy + 10 * math.sin(t * 4.5)
    fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

def demo9():
    SEQ = [("T", "I'm shopping with *your account.*", ["hcu", "hcub"], None),
           ("T", "One. You *only* use a password.", ["s1a"], None),
           ("B", "Two-step login. *Blocked.*", ["s1b", "s1c"], 1),
           ("T", "Two. *Same password* everywhere.", ["s2a"], None),
           ("B", "A *different key* for every door.", ["s2b"], 2),
           ("T", "Three. You tap *my deal links.*", ["s3a"], None),
           ("B", "*Don't tap.* Type the address.", ["s3b", "s3c"], 3),
           ("T", "Ugh. *Locked out.*", ["e1"], None)]
    voiced = []; t = 0.12
    for i, (who, txt, ims, blk) in enumerate(SEQ):
        s = say_thief(txt, f"d9_t{i}") if who == "T" else say(txt, f"d9_b{i}"); voiced.append((t, who, txt, s, ims, blk)); t += dur(s) + 0.22
    total = t + 0.9; LEV = [1.0, 0.8, 0.62, 0.45]
    shots, blocks = [], []
    for i, (t0, who, txt, s, ims, blk) in enumerate(voiced):
        a = 0 if i == 0 else t0 - 0.08; b = (voiced[i + 1][0] - 0.08) if i + 1 < len(voiced) else total
        if len(ims) == 1: shots.append((a, b, ims[0], 1.0, 1.08, 0.55, 0.45))
        else: m = a + (b - a) * 0.45; shots += [(a, m, ims[0], 1.0, 1.05, 0.55, 0.45), (m, b, ims[1], 1.18, 1.24, 0.55, 0.43)]
        if blk: blocks.append((t0 + dur(s) * 0.55, blk))
    T_END = voiced[-1][0]
    def draw(t):
        fr = shots_draw(t, shots)
        lv = 0
        for bt, k in blocks:
            if t >= bt: lv = k
        shake = max([max(0, 1 - (t - bt) / 0.35) for bt, _ in blocks if t >= bt] + [0])
        talking = any(w == "T" and t0 <= t < t0 + dur(s) for (t0, w, _, s, _, _) in voiced)
        fade = ease((t - (T_END + 0.5)) / 1.0) if t > T_END + 0.5 else 0
        if fade < 1: put_thief(fr, t, LEV[lv] * (0.4 + 0.6 * pop(t / 0.4)), talking, shake, fade)
        for bt, k in blocks:
            if bt <= t < bt + 1.0: tag(fr, "BLOCKED", W * 0.74, H * 0.17 + 140, GREEN, size=56, rot=-8, sc=0.5 + 0.5 * pop((t - bt) / 0.3), alpha=1 - ease((t - bt - 0.75) / 0.25))
        for i, (t0, who, txt, s, _, _) in enumerate(voiced):
            end = min(t0 + dur(s) + 0.25, voiced[i + 1][0] - 0.02) if i + 1 < len(voiced) else t0 + dur(s) + 0.6
            if t0 <= t < end:
                kinetic(fr, txt, t - t0, dur(s), y=1300, col=((255, 120, 110) if who == "T" else (255, 255, 255)), key=YELLOW)
        return fr
    ev = [(t0, s, 1.0) for (t0, _, _, s, _, _) in voiced] + [(bt, sfx("hit"), 0.9) for bt, _ in blocks] + [(bt + 0.05, sfx("ding"), 0.35) for bt, _ in blocks] + \
         [(sh[0], sfx("whoosh"), 0.25) for sh in shots[1:]] + [(T_END + 0.5, M.sfx2("rumble"), 0.6), (T_END + 0.5, sfx("whoosh"), 0.8)]
    encode("demo9_도둑시점", total, draw, mix(total, ev), BGM)

if __name__ == "__main__":
    for k in (sys.argv[1:] or ["demo7", "demo8", "demo9"]): globals()[k]()

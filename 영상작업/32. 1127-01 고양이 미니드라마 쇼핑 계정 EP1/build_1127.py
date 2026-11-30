# -*- coding: utf-8 -*-
"""
build_1127.py — LUMIVANI 숏폼 1127-01 「고양이 미니 드라마 EP.1: 쇼핑 계정」 조립 스크립트
(1112-01과 같은 정보 3가지, 이번 주 컨셉 비교 4편째 = demo8 고양이 미니 드라마 + demo2 새 편집 방식)

새 편집(demo2): 위 제목 띠·아래 로고 띠·왼쪽 아래 바니 없이 **화면 전체 그림**, 가운데 큰 자막(단어 팝), 2초 안팎마다 컷 또는 확대 점프 + 컷마다 '휙'
줄거리(demo8):
  1막 사건   0~5초  Seedance 돌진 훅(d6) — 블프 할인 봉투를 누르는 순간 카메라가 화면 속 바다로, 봉투가 낚싯바늘에 걸려 끌려 올라감
  시간 점프        "3 MINUTES LATER..." 검은 카드
  2막 피해         모르는 주문 ORDER PLACED ×3 — 연기 손이 선물을 낚아챔(hcu·hcub)
  3막 되찾기       정보 3가지(1/3 2단계 로그인 · 2/3 새 비밀번호 · 3/3 링크 대신 주소 직접) + 장면마다 다른 아이콘 연출
  4막 반전         "Phew. Safe." → 새 문자 알림(빨강 깜빡임) → 화면 멈춤(세피아) + TO BE CONTINUED / EP.2 MONDAY(사이버먼데이 11/30)
그림: 22번 편(1112-01) 그림 재사용(반짝이 표시 지움) / 공용 함수는 29번 편 make_demos.py
사용법(편 폴더): PREVIEW="1,7,12" python3 build_1127.py / CHUNK="0,200" python3 build_1127.py → 조각 이어 붙인 뒤 python3 build_1127.py audio
"""
import os, sys, glob, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)
P29 = os.path.join(UP, "29. 1124-01 바니 잔소리 쇼핑 계정 3가지")
sys.path.insert(0, P29); sys.path.insert(0, UP)
import make_demos as M
from make_demos import W, H, SR, FPS, YELLOW, RED, GREEN, TEAL, ease, pop, cam, kinetic, bubble, tag, flash, sfx
sys.path.insert(0, HERE); import icon_fx_1127 as FX

EP = "1127-01"
AUDIO_ONLY = len(sys.argv) > 1 and sys.argv[1].lower() == "audio"
PREVIEW = os.environ.get("PREVIEW")
FINAL_DIR = os.path.join(HERE, "final"); os.makedirs(FINAL_DIR, exist_ok=True)
OUT = os.path.join(FINAL_DIR, f"{EP}_final.mp4")
WORK = os.path.join(HERE, "_build"); os.makedirs(WORK, exist_ok=True)
NDIR = os.path.join(WORK, "narr"); os.makedirs(NDIR, exist_ok=True)
M.WORK = NDIR                                             # 나레이션 캐시를 이 편 폴더에
RAW = os.path.join(WORK, "video_noaudio.mp4")
CLIP = os.path.join(P29, "Seedance_클립", "d6_돌진훅_seedance.mp4")   # ClipReader가 _clean(반짝이 지운 것)을 씀
BGM_BELOW_DB = 18.0          # 4번 owies-ukulele = 18
BASE_Z = 1.12                # Flow 그림(위아래 20%는 빈 배경)을 전체 화면에 꽉 차게
CAP_Y = 1300

LINES = {
    "n0": "He took *the bait.*",
    "n1": "Orders he *never made.*",
    "n2": "Someone is shopping with *his account!*",
    "n3": "So Lumi *locked it down.*",
    "n4": "One. *Two-step login.*",
    "n5": "A stolen password alone *won't work.*",
    "n6": "Two. A *new password* for every store.",
    "n7": "One leak won't open *them all.*",
    "n8": "Three. No more *deal links.*",
    "n9": "He types the store's address *himself.*",
    "n10": "Safe... *for now.*",
    "n11": "Wait... *who sent that?*",
}
def img(n): return M.load(os.path.join(M.P22, f"1112-01_{n}.jpg"))
def sepia(fr):
    g = np.asarray(fr.convert("L"), np.float32)[..., None] * np.array([1.0, 0.86, 0.62], np.float32)
    return Image.fromarray(g.clip(0, 255).astype(np.uint8)).convert("RGBA")
def tint(fr, col, a):
    if a <= 0: return fr
    return Image.blend(fr.convert("RGB"), Image.new("RGB", (W, H), col), min(1, a)).convert("RGBA")

# ---------------- 타임라인 ----------------
N = {}; T = {}; EV = {}
def build():
    for k, txt in LINES.items(): N[k] = M.say(txt, f"e1127_{k}")
    d = lambda k: len(N[k]) / SR
    T["n0"] = 3.55; A_END = 5.0
    CARD0, B0 = A_END, A_END + 1.0
    T["n1"] = B0 + 0.9; T["n2"] = T["n1"] + d("n1") + 0.25; B_END = T["n2"] + d("n2") + 0.4
    C0 = B_END; T["n3"] = C0 + 0.15
    T1 = T["n3"] + d("n3") + 0.3; T["n4"] = T1 + 0.15; T["n5"] = T["n4"] + d("n4") + 0.9
    T2 = T["n5"] + d("n5") + 0.35; T["n6"] = T2 + 0.15; T["n7"] = T["n6"] + d("n6") + 1.1
    T3 = T["n7"] + d("n7") + 0.35; T["n8"] = T3 + 0.15; T["n9"] = T["n8"] + d("n8") + 1.3
    D0 = T["n9"] + d("n9") + 0.4; T["n10"] = D0 + 1.0
    BUZZ = T["n10"] + d("n10") + 0.35; T["n11"] = BUZZ + 0.6; FRZ = T["n11"] + d("n11") + 0.2
    total = FRZ + 2.8
    EV.update(A_END=A_END, CARD0=CARD0, B0=B0, B_END=B_END, C0=C0, T1=T1, T2=T2, T3=T3, D0=D0, BUZZ=BUZZ, FRZ=FRZ, total=total)
    m9 = T["n9"] + d("n9") / 2
    EV["shots"] = [  # (시작, 끝, 그림, z0, z1, cx, cy) — 2초 안팎 컷 + 확대 점프
        (B0, B0 + 0.9, "hcu", 1.00, 1.05, 0.55, 0.47),
        (B0 + 0.9, T["n2"] - 0.1, "hcub", 1.05, 1.10, 0.55, 0.47),
        (T["n2"] - 0.1, B_END, "hcub", 1.45, 1.55, 0.42, 0.45),     # 연기 손·휴대전화 확대
        (C0, T1, "s1a", 1.00, 1.06, 0.55, 0.50),
        (T1, T["n5"] - 0.1, "s1b", 1.00, 1.06, 0.55, 0.50),
        (T["n5"] - 0.1, T2, "s1c", 1.25, 1.35, 0.45, 0.48),          # 연기 손이 방패에 튕김
        (T2, T["n7"] - 0.1, "s2b", 1.00, 1.06, 0.55, 0.52),
        (T["n7"] - 0.1, T3, "s2b", 1.60, 1.70, 0.68, 0.62),          # 색이 다른 열쇠 3개
        (T3, T["n9"] - 0.1, "s3b", 1.05, 1.12, 0.50, 0.50),          # 루미 '멈춤'
        (T["n9"] - 0.1, m9, "s3c", 1.00, 1.06, 0.55, 0.52),
        (m9, D0, "s3c", 1.40, 1.50, 0.40, 0.47),                      # 주소창 확대
    ]
    EV["fx"] = [("notif", T["n4"] + 0.1), ("meter", T["n6"] + 0.2), ("swipe", T["n8"] + 0.1)]
    EV["steps"] = [(T1, T2, "1/3  TWO-STEP LOGIN"), (T2, T3, "2/3  NEW PASSWORDS"), (T3, D0, "3/3  NO LINKS")]
    return total


# ---------------- 자막(11/27 사용자 지적: 글자끼리 겹침 → 겹치지 않게, 가시성·가독성) ----------------
#  ① 자막은 최대 2줄 — 넘치면 글자 크기를 92 → 76까지 줄여 2줄에 맞춤(그래도 넘치면 단어 경계에서 두 번에 나눠 보여 줌)
#  ② 자막 윗변을 CAP_TOP에 고정(아래로만 늘어남) → 위쪽 연출 칸(~1150)과 절대 안 겹침
CAP_TOP, CAP_MAXW = 1215, 940
def _nlines(text, size):
    f = ImageFont.truetype(M.FXB, size); sp = f.getlength(" ") * 1.45; n, cw = 1, 0
    for w, _ in M.parse(text):
        ww = f.getlength(w)
        if cw and cw + sp + ww > CAP_MAXW: n += 1; cw = ww
        else: cw += (sp if cw else 0) + ww
    return n
_CAPS = {}
def _fit(text):
    if text in _CAPS: return _CAPS[text]
    for size in range(92, 75, -2):
        if _nlines(text, size) <= 2: _CAPS[text] = [(text, size, 1.0)]; return _CAPS[text]
    w = text.split(" "); best = None
    for k in range(1, len(w)):
        a, b = " ".join(w[:k]), " ".join(w[k:])
        if a.count("*") % 2: continue
        if _nlines(a, 84) <= 2 and _nlines(b, 84) <= 2:
            sc = abs(len(a) - len(b))
            if best is None or sc < best[0]: best = (sc, a, b)
    a, b = best[1], best[2]; r = len(a.split(" ")) / len(w)
    _CAPS[text] = [(a, 84, r), (b, 84, 1 - r)]; return _CAPS[text]
LH_K, SP_K = 1.32, 1.45     # 줄 간격(글자 크기의 1.32배), 단어 간격(기본 띄어쓰기의 1.45배) — 테두리끼리 붙지 않게
def kin2(frame, text, t, dur, y, size):
    """make_demos.kinetic과 같은 단어 팝, 줄·단어 간격을 넓히고 테두리를 얇게(가독성)"""
    if t < 0: return
    words = M.parse(text); f = ImageFont.truetype(M.FXB, size); sp = f.getlength(" ") * SP_K
    lines, cur, cw = [], [], 0
    for w, k in words:
        ww = f.getlength(w)
        if cur and cw + sp + ww > CAP_MAXW: lines.append(cur); cur, cw = [], 0
        cur.append((w, k)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    n = len(words); step = max(0.06, min(0.32, dur * 0.8 / max(1, n)))
    lh = int(size * LH_K); top = y - lh * len(lines) / 2; idx = 0; d = ImageDraw.Draw(frame)
    for li, ln in enumerate(lines):
        tw = sum(f.getlength(w) for w, _ in ln) + sp * (len(ln) - 1); x = (W - tw) / 2
        for w, k in ln:
            u = (t - idx * step) / 0.16; idx += 1
            if u < 0: x += f.getlength(w) + sp; continue
            sc = 0.55 + 0.45 * pop(u); fs = ImageFont.truetype(M.FXB, int(size * sc))
            wx = x + (f.getlength(w) - fs.getlength(w)) / 2; wy = top + li * lh + (size - size * sc) / 2
            d.text((wx, wy), w, font=fs, fill=(YELLOW if k else (255, 255, 255)), stroke_width=max(3, int(7 * sc)), stroke_fill=(0, 0, 0))
            x += f.getlength(w) + sp
_GRAD = None
def cap_shade(fr):
    """자막 칸 뒤 아주 옅은 어둠(위아래로 부드럽게 사라짐) — 밝고 복잡한 배경에서도 글자가 또렷하게"""
    global _GRAD
    if _GRAD is None:
        y = np.arange(H, dtype=np.float32); a = np.clip(1 - np.abs(y - (CAP_TOP + 110)) / 260, 0, 1) ** 1.5 * 120
        _GRAD = Image.fromarray(np.repeat(np.stack([np.zeros(H), np.zeros(H), np.zeros(H), a], 1)[:, None, :], W, 1).astype(np.uint8), "RGBA")
    fr.alpha_composite(_GRAD)
def caption(fr, text, t, dur):
    parts = _fit(text); t0 = 0.0
    for i, (txt, size, r) in enumerate(parts):
        dd = dur * r
        if t < t0 + dd or i == len(parts) - 1:
            n = _nlines(txt, size); lh = int(size * LH_K)
            kin2(fr, txt, t - t0, dd, CAP_TOP + lh * n / 2, size); return
        t0 += dd


# ---------------- 자막 시간(11/27 사용자 지적: 앞 자막이 사라지기 전에 새 자막이 떠서 겹침) ----------------
#  앞 자막은 말이 끝나고 0.3초 뒤(또는 다음 자막 0.15초 전 중 빠른 쪽)까지 보이고, 마지막 0.12초 동안 서서히 사라짐
#  → 다음 자막은 앞 자막이 완전히 사라진 뒤 최소 0.15초 지나서 뜸
CAP_FADE, CAP_GAP = 0.12, 0.15
_WIN = None
def cap_windows():
    global _WIN
    if _WIN is None:
        ks = sorted(T, key=lambda k: T[k]); _WIN = []
        for i, k in enumerate(ks):
            end = T[k] + len(N[k]) / SR + 0.3
            if i + 1 < len(ks): end = min(end, T[ks[i + 1]] - CAP_GAP)
            if k == "n11": end = min(end, EV["FRZ"] + 0.3)
            _WIN.append((k, T[k], end))
    return _WIN

# ---------------- 그림 ----------------
_rd = None; _frz = {}
def clip_frame(t):
    global _rd
    n = int(t * FPS)
    if _rd is None or n < _rd.i: _rd = M.ClipReader(CLIP)
    fr, _ = _rd.get(n); return fr.copy().convert("RGBA")

def draw(t):
    e = EV; d = lambda k: len(N[k]) / SR
    if t < e["A_END"]:                                      # 1막: Seedance 돌진 훅
        fr = clip_frame(t)
        if 0.1 <= t < 1.15: bubble(fr, "Black Friday! 90% off? Tap it!", t - 0.1, x=60, y=230)
        tag(fr, "EP.1", 110, 120, (20, 20, 20), size=46)
    elif t < e["B0"]:                                       # 시간 점프 카드
        fr = Image.new("RGBA", (W, H), (12, 12, 14, 255)); kinetic(fr, "*3 MINUTES* LATER...", t - e["CARD0"], 0.5, y=H / 2, size=100)
    elif t < e["D0"]:                                       # 2막·3막: 컷 + 확대 점프
        sh = next((s for s in e["shots"] if s[0] <= t < s[1]), e["shots"][-1])
        a, b, n, z0, z1, cx, cy = sh; u = (t - a) / max(0.1, b - a)
        z = BASE_Z * (z0 + (z1 - z0) * ease(u)) * (1 + 0.06 * max(0, 1 - (t - a) / 0.1))
        fr = cam(img(n), z, cx, cy).convert("RGBA")
        if t < e["B_END"]:                                  # 모르는 주문이 쏟아짐
            uu = t - e["B0"]
            for k in range(3):
                s0 = 0.25 + k * 0.4
                if uu >= s0: tag(fr, "ORDER PLACED", W * 0.5 + (k - 1) * 40, 330 + k * 135, RED, size=60, rot=(-6, 4, -2)[k], sc=0.5 + 0.5 * pop((uu - s0) / 0.3))
        for k, t0 in e["fx"]: fr = FX.popup(fr, k, t - t0)
        for (s0, s1, lab) in e["steps"]:                    # 1/3 2/3 3/3 (흐림 연출 위에 또렷하게)
            if s0 <= t < s1: tag(fr, lab, W / 2, 250, GREEN, size=56, sc=0.5 + 0.5 * pop((t - s0) / 0.3))
    else:                                                   # 4막: 안심 → 새 문자 → 멈춤
        tc = min(t, e["FRZ"]); u = tc - e["D0"]
        fr = cam(img("e1"), BASE_Z * (1.0 + 0.10 * ease(u / 4)) * ((1 + 0.25 * ease((tc - e["BUZZ"]) / 0.25)) if tc >= e["BUZZ"] else 1), 0.62, 0.45).convert("RGBA")
        if u < e["BUZZ"] - e["D0"] - 0.1: bubble(fr, "Phew. Safe.", u, x=60, y=230)
        if tc >= e["BUZZ"]:
            fr = tint(fr, (200, 20, 20), 0.18 * (0.5 + 0.5 * math.sin((tc - e["BUZZ"]) * 12)))
            dx = 8 * math.sin(tc * 70) * max(0, 1 - (tc - e["BUZZ"]) / 0.5)
            tag(fr, "NEW MESSAGE", W / 2 + dx, 330, RED, size=76, sc=0.5 + 0.5 * pop((tc - e["BUZZ"]) / 0.3))
        if t >= e["FRZ"]:
            if "f" not in _frz: _frz["f"] = sepia(fr)
            fr = _frz["f"].copy(); k = t - e["FRZ"]
            if k < 0.1: fr = flash(fr, 0.6 * (1 - k / 0.1))
            tag(fr, "TO BE CONTINUED...", W / 2, 1520, (30, 30, 30), size=80, sc=0.5 + 0.5 * pop(k / 0.3))
            if k > 0.8: tag(fr, "EP.2 ON MONDAY", W / 2, 1680, TEAL, size=56, sc=0.5 + 0.5 * pop((k - 0.8) / 0.3))
            if k > 1.2:
                f = ImageFont.truetype(M.FXB, 44); s = "LUMIVANI"; ImageDraw.Draw(fr).text(((W - f.getlength(s)) / 2, 150), s, font=f, fill=TEAL + (int(255 * ease((k - 1.2) / 0.3)),), stroke_width=3, stroke_fill=(0, 0, 0))
    if t >= EV["B0"] and any(s0 <= t < e0 for _, s0, e0 in cap_windows()): cap_shade(fr)
    for key, t0, t_end in cap_windows():                    # 가운데 큰 자막(단어 팝) — 한 번에 하나만
        if t0 <= t < t_end:
            dd = d(key); al = 1 - ease((t - (t_end - CAP_FADE)) / CAP_FADE)
            if al >= 0.999: caption(fr, LINES[key], t - t0, dd)
            else:                                           # 사라지는 중: 따로 그려서 투명도를 낮춰 얹음
                lay = Image.new("RGBA", fr.size, (0, 0, 0, 0)); caption(lay, LINES[key], t - t0, dd)
                lay.putalpha(lay.getchannel("A").point(lambda v: int(v * max(0.0, al)))); fr.alpha_composite(lay)
    return fr.convert("RGB")

def cuts():
    e = EV; c = [e["CARD0"], e["B0"]] + [s[0] for s in e["shots"][1:]] + [e["D0"]]
    return sorted(set(round(x, 3) for x in c))


# ---------------- 부드러운 바람 소리(11/27 사용자 지적: 종이 비비는 듯한 소리가 깨지고 너무 큼) ----------------
#  기존 rush·whoosh = 날 백색소음(고음 '쉭' 그대로) → 1.3~1.6초 rms -11dB·peak -0.7dB로 영상 전체에서 가장 큼
#  → 고음을 깎은(저역 통과 900Hz) 소음 + 낮게 내려가는 음, 크기도 낮춤
def soft_air(d, amp, f0=520, f1=140):
    from scipy.signal import butter, sosfilt
    rng = np.random.default_rng(11); n = int(SR * d); t = np.arange(n) / SR
    x = sosfilt(butter(2, 900, "low", fs=SR, output="sos"), rng.standard_normal(n)).astype(np.float32)
    x /= np.max(np.abs(x)) + 1e-9; env = np.sin(np.pi * t / d) ** 2
    f = f0 + (f1 - f0) * t / d; sw = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    return ((x * 0.65 + sw) * env * amp).astype(np.float32)


# ---------------- 매끈한 효과음(11/27 사용자 지적: 0~5초에 '지직' 잡음) ----------------
#  원인: make_demos의 reel(3.75초)·bubble(2.7초)은 0.04~0.07초짜리 짧은 음을 페이드 없이 이어 붙여 음이 바뀔 때마다 파형이 끊김
#        → reel은 초당 25번 '딸깍'(지직), bubble도 같은 구조
#  조치: 음마다 부드러운 시작·끝(코사인 창)을 주고, 이어 붙이지 않고 겹쳐 더함 → 끊김 0
def _win(n, a=0.25):
    w = np.ones(n, np.float32); k = max(1, int(n * a)); r = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))).astype(np.float32)
    w[:k] = r; w[-k:] = r[::-1]; return w
def glide(f0, f1, d, amp):
    n = int(SR * d); t = np.arange(n) / SR; f = f0 + (f1 - f0) * (t / d) ** 0.7
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * _win(n, 0.3) * amp).astype(np.float32)
def smooth_bubbles():                                       # 물속 '뽀글' 4번(겹쳐 더함)
    out = np.zeros(int(SR * 0.6), np.float32)
    for k, (t0, f0) in enumerate(((0.0, 380), (0.11, 520), (0.2, 440), (0.33, 600))):
        g = glide(f0, f0 * 1.9, 0.09, 0.07); i = int(t0 * SR); out[i:i + len(g)] += g
    return out
def smooth_yank():                                          # 바늘이 쑥 끌려 올라가는 '쓔웅'(낮→높, 부드러운 바람 섞음)
    return glide(220, 760, 0.55, 0.14) + soft_air(0.55, 0.06, 400, 900)


# ---------------- 툭툭 소리 제거(11/27 사용자 지적: "3 MINUTES LATER" 장면에서 툭툭) ----------------
#  측정: 검은 카드 동안 5.00초(+19dB)·5.35초(+15dB)에 tick 2번, 카드 끝 6.00초에 hit(+32dB, 소음이 첫 샘플부터 최대 크기로 시작)
#  조치: tick 2번 → 시간이 흐르는 느낌의 부드러운 바람 하나 / hit → 낮고 부드러운 '둥'(시작 8ms 페이드, 소음 없음)
#        나머지 효과음도 모두 시작 5ms·끝 15ms 페이드를 붙여 첫 샘플부터 최대 크기로 시작하지 않게
def soft_thump(amp=0.5):
    n = int(SR * 0.45); t = np.arange(n) / SR; f = 95 - 45 * t / 0.45
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    a = int(SR * 0.02); x[:a] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a)))
    r = int(SR * 0.03); x[-r:] *= np.linspace(1, 0, r)
    return (x * amp).astype(np.float32)
def edge(x, a=0.005, r=0.015):
    x = np.array(x, np.float32, copy=True); na, nr = min(len(x) // 2, int(SR * a)), min(len(x) // 2, int(SR * r))
    if na > 1: x[:na] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, na))).astype(np.float32)
    if nr > 1: x[-nr:] *= np.linspace(1, 0, nr).astype(np.float32)
    return x

# ---------------- 메인 ----------------
def main():
    total = build(); nf = int(math.ceil(total * FPS)); total = nf / FPS; EV["total"] = total
    print(f"total {total:.2f}s ({nf} frames)")
    for k, t0 in T.items(): print(f"  {k} @{t0:.2f}+{len(N[k]) / SR:.2f}  {LINES[k]}")
    if not AUDIO_ONLY:
        if PREVIEW:
            pdir = os.path.join(HERE, "preview"); os.makedirs(pdir, exist_ok=True)
            for ts in sorted(float(x) for x in PREVIEW.split(",")):
                draw(min(nf - 1, int(round(ts * FPS))) / FPS).save(os.path.join(pdir, f"t{ts:05.2f}.png"))
            print("preview saved"); return
        CH = os.environ.get("CHUNK")
        fa, fb = (int(x) for x in CH.split(",")) if CH else (0, nf); fb = min(fb, nf)
        part = os.path.join(WORK, f"part_{fa:05d}.mp4") if CH else RAW
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-b:v", "10M", "-maxrate", "14M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-profile:v", "high", part], stdin=subprocess.PIPE)
        for fi in range(fa, fb): ff.stdin.write(draw(fi / FPS).tobytes())
        ff.stdin.close(); ff.wait(); print("part", fa, fb, "of", nf); return

    # ---------------- 오디오 ----------------
    import soundfile as sf
    from scipy.signal import resample_poly
    e = EV
    track = np.zeros(int(round(total * SR)), np.float32)
    def add(t0, x, g=1.0):
        i0 = int(t0 * SR); x = (x * g)[:max(0, len(track) - i0)]; track[i0:i0 + len(x)] += x
    for k, t0 in T.items(): add(t0, N[k])
    sp = np.concatenate([N[k] for k in T]); pk = np.max(np.abs(track)); track *= 0.89 / pk; sp = sp * (0.89 / pk)
    fx = [(1.0, soft_air(1.0, 0.16), 1.0), (2.7, smooth_bubbles(), 1.0), (3.75, smooth_yank(), 1.0), (0.15, sfx("pop"), 0.6),
          (e["CARD0"] + 0.05, soft_air(0.85, 0.07, 300, 600), 1.0), (e["B0"], soft_thump(0.2), 1.0)]
    fx += [(e["B0"] + 0.25 + k * 0.4, sfx("pop"), 0.8) for k in range(3)]
    fx += [(c - 0.08, soft_air(0.28, 0.10, 700, 300), 1.0) for c in cuts() if c > e["B0"] + 0.1]
    fx += [(s0 + 0.05, sfx("ding"), 0.35) for s0, _, _ in e["steps"]]
    fx += [(e["BUZZ"], sfx("buzz"), 0.55), (e["BUZZ"] + 0.25, sfx("buzz"), 0.45), (e["FRZ"], soft_thump(0.24), 1.0)]   # 11/27: 귀 아픔 지적 → 낮춤
    for t0, x, g in fx: add(t0, edge(x), g)
    for k, t0 in e["fx"]: add(t0, edge(FX.sfx(SR, k)), 0.55)
    track = np.clip(track, -0.97, 0.97)
    ndb = 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    bgm = (sorted(glob.glob(os.path.join(HERE, "*bgm.mp3"))) or [None])[0]
    pr = os.path.join(WORK, "bgm_full.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bgm, "-ac", "2", "-ar", "48000", pr], check=True)
    m, _ = sf.read(pr, dtype="float32"); n48 = int(round(total * 48000))
    if len(m) < n48: m = np.concatenate([m] * (n48 // len(m) + 1))
    lb = m[:n48]; gain = (ndb - BGM_BELOW_DB) - 20 * math.log10(np.sqrt(np.mean(lb ** 2)) + 1e-9)
    env = np.ones(n48, np.float32); fi_ = int(0.4 * 48000); env[:fi_] = np.linspace(0, 1, fi_)
    f0 = int(e["BUZZ"] * 48000); f1 = int(e["FRZ"] * 48000)      # 새 문자가 오면 음악이 줄고, 화면이 멈추면 뚝 끊김(긴장감)
    env[f0:f1] = np.linspace(1, 0.35, f1 - f0); env[f1:] = 0
    k_ = int(0.04 * 48000); env[f1 - k_:f1] *= np.linspace(1, 0, k_)
    nar = resample_poly(track, 2, 1).astype(np.float32); nar = np.pad(nar, (0, max(0, n48 - len(nar))))[:n48]
    mixd = nar[:, None] + lb * (10 ** (gain / 20)) * env[:, None]
    p2 = np.max(np.abs(mixd))
    if p2 > 0.98: mixd *= 0.98 / p2
    MIXW = os.path.join(WORK, "mix.wav"); sf.write(MIXW, mixd.astype(np.float32), 48000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", RAW, "-i", MIXW, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print(f"BGM {os.path.basename(bgm)} gain {gain:+.1f} dB")
    json.dump({"events": {k: v for k, v in EV.items()}, "lines": {k: [T[k], len(N[k]) / SR, LINES[k]] for k in T}},
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False, default=str)
    print("done", OUT)

if __name__ == "__main__":
    main()

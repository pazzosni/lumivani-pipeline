# -*- coding: utf-8 -*-
"""
build_drama.py — LUMIVANI 고양이 미니 드라마 시즌1 공용 조립 스크립트 (EP.2~EP.6, 2026-11-27)
1127-01(build_1127.py)의 규칙을 그대로 공용화:
  · 새 편집: 띠 없는 전체 화면 그림, 2초 안팎 컷 + 확대 점프, 컷마다 부드러운 바람 소리
  · 자막: 가운데 큰 글자 단어 팝, 최대 2줄(넘치면 92→76 축소), 윗변 y=1215 고정, 줄 간격 1.32·단어 간격 1.45·테두리 7px,
          자막 뒤 옅은 어둠, 앞 자막이 0.12초 동안 사라진 뒤 최소 0.15초 지나 다음 자막
  · 연출 글자·아이콘 카드는 자막 칸(1215~) 위쪽에만
  · 효과음: 날 백색소음·이어 붙인 짧은 음·첫 샘플부터 최대 크기 금지 → soft_air·glide·soft_thump + 모든 효과음 edge 페이드, 나레이션보다 작게
편마다 편 폴더에 ep.py(대사·장면·연출 설정)와 icon_fx.py(그 편만의 아이콘 연출 3종)를 둠
사용법(편 폴더에서): python3 ../build_drama.py check / PREVIEW="1,5" python3 ../build_drama.py / CHUNK="0,210" python3 ../build_drama.py / python3 ../build_drama.py audio
"""
import os, sys, glob, math, json, subprocess, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont

EPD = os.getcwd()                                           # 편 폴더(여기서 실행)
UP = os.path.dirname(os.path.abspath(__file__))             # 영상작업
P29 = os.path.join(UP, "29. 1124-01 바니 잔소리 쇼핑 계정 3가지")
sys.path.insert(0, P29); sys.path.insert(0, UP); sys.path.insert(0, EPD)
import make_demos as M
from make_demos import W, H, SR, FPS, YELLOW, RED, GREEN, TEAL, ease, pop, cam, bubble, tag, flash, sfx
from wm_clean import clean as wm_clean
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
C = _load("ep", os.path.join(EPD, "ep.py"))
FX = _load("icon_fx", os.path.join(EPD, "icon_fx.py"))

MODE = sys.argv[1].lower() if len(sys.argv) > 1 else ""
AUDIO_ONLY = MODE == "audio"
PREVIEW = os.environ.get("PREVIEW")
EP = C.EP
FINAL_DIR = os.path.join(EPD, "final"); os.makedirs(FINAL_DIR, exist_ok=True)
OUT = os.path.join(FINAL_DIR, f"{EP}_final.mp4")
WORK = os.path.join(EPD, "_build"); os.makedirs(WORK, exist_ok=True)
NDIR = os.path.join(WORK, "narr"); os.makedirs(NDIR, exist_ok=True); M.WORK = NDIR
RAW = os.path.join(WORK, "video_noaudio.mp4")
BASE_Z = 1.12
CAP_TOP, CAP_MAXW = 1215, 940
LH_K, SP_K = 1.32, 1.45
CAP_FADE, CAP_GAP = 0.12, 0.15

# ---------------- 그림 찾기 ----------------
_IMG = {}
def img(name):
    """'1130-01_s1' 처럼 편번호_이름. 편 폴더 → 영상작업 아래 모든 편 폴더 순서로 찾음. 반짝이 표시 지우고 전체 화면으로 채움"""
    if name in _IMG: return _IMG[name]
    p = None
    for d in [EPD] + sorted(glob.glob(os.path.join(UP, "*"))):
        q = os.path.join(d, name + ".jpg")
        if os.path.exists(q): p = q; break
    if not p: raise FileNotFoundError(name + ".jpg 없음")
    im = wm_clean(Image.open(p).convert("RGB")); s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    _IMG[name] = im.crop((x0, y0, x0 + W, y0 + H)); return _IMG[name]

def hook_path():
    for n in ("hook_seedance_clean.mp4", "hook_seedance.mp4"):
        p = os.path.join(EPD, "Seedance_클립", n)
        if os.path.exists(p): return p
    return None
def ensure_clean_hook():
    src = os.path.join(EPD, "Seedance_클립", "hook_seedance.mp4"); dst = src.replace(".mp4", "_clean.mp4")
    if os.path.exists(src) and not os.path.exists(dst):
        import wm_clean as WC
        if hasattr(WC, "clean_clip"): WC.clean_clip(src, dst)

# ---------------- 타임라인 ----------------
N = {}; T = {}; EV = {}
def dur(k): return len(N[k]) / SR
def build():
    for k, txt in C.LINES.items(): N[k] = M.say(txt, f"{EP}_{k}")
    t = 0.0; beats = []
    hk = C.HOOK
    for k, at in hk["lines"]: T[k] = at
    t = max(hk["len"], max((T[k] + dur(k) + 0.3 for k, _ in hk["lines"]), default=0))
    EV["HOOK_END"] = hk["len"]; EV["after_hook"] = t
    if getattr(C, "CARD", None):
        EV["CARD0"] = t; t += C.CARD["len"]
    prev_step = None
    for b in C.BEATS:
        gap = b.get("gap", 0.3)
        if b.get("step") and b.get("step") != prev_step: gap = max(gap, 0.45)
        t0 = t + (gap if beats or getattr(C, "CARD", None) is None else 0.25)
        k = b.get("key")
        if k:
            T[k] = t0 + b.get("lead", 0.15); end = T[k] + dur(k) + 0.25
        else:
            end = t0 + b["len"]
        beats.append(dict(b, start=t0 if beats else t, end=end)); t = end; prev_step = b.get("step") or prev_step
    for i in range(len(beats) - 1): beats[i]["end"] = beats[i + 1]["start"]
    EV["beats"] = beats
    cl = C.CLIFF; c0 = t + 0.35; EV["C0"] = c0
    T[cl["line1"]] = c0 + cl.get("lead1", 1.0)
    EV["BUZZ"] = T[cl["line1"]] + dur(cl["line1"]) + 0.35
    T[cl["line2"]] = EV["BUZZ"] + 0.6
    EV["FRZ"] = T[cl["line2"]] + dur(cl["line2"]) + 0.2
    total = EV["FRZ"] + 2.8; EV["total"] = total
    return total

# ---------------- 자막 ----------------
def _nlines(text, size):
    f = ImageFont.truetype(M.FXB, size); sp = f.getlength(" ") * SP_K; n, cw = 1, 0
    for w, _ in M.parse(text):
        ww = f.getlength(w)
        if cw and cw + sp + ww > CAP_MAXW: n += 1; cw = ww
        else: cw += (sp if cw else 0) + ww
    return n
_CAPS = {}
def _lines_at(text, size, brk=None):
    """그 크기에서 줄 나누기. brk가 있으면 그 단어 뒤에서 한 번 줄바꿈(둘 다 폭 안에 들어갈 때만)"""
    f = ImageFont.truetype(M.FXB, size); sp = f.getlength(" ") * SP_K; ws = M.parse(text)
    wid = lambda ln: sum(f.getlength(w) for w, _ in ln) + sp * (len(ln) - 1)
    if brk is not None:
        a_, b_ = ws[:brk], ws[brk:]
        return [a_, b_] if a_ and b_ and wid(a_) <= CAP_MAXW and wid(b_) <= CAP_MAXW else None
    lines, cur, cw = [], [], 0
    for w, k in ws:
        ww = f.getlength(w)
        if cur and cw + sp + ww > CAP_MAXW: lines.append(cur); cur, cw = [], 0
        cur.append((w, k)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    return lines
def _fit(text):
    """자막 배치: [(조각 글자, 크기, 비율, 줄 목록)] — 2026-12-04: 한 화면에 2줄로 다 보여 주는 것을 우선.
    ① 92→76 그대로 2줄 ② 92→64에서 문장부호(. ? ! ,) 뒤 줄바꿈으로 2줄(문장 단위로 끊는 게 더 읽기 쉬움) ③ 76→68 아무 데서나 2줄 ④ 그래도 안 되면 두 조각(예전 방식)"""
    if text in _CAPS: return _CAPS[text]
    ws = M.parse(text)
    for size in range(92, 75, -2):
        ln = _lines_at(text, size)
        if len(ln) <= 2: _CAPS[text] = [(text, size, 1.0, ln)]; return _CAPS[text]
    punct = [i + 1 for i, (w, _) in enumerate(ws[:-1]) if w[-1] in ".?!,"]
    for size in range(92, 63, -2):
        for i in sorted(punct, key=lambda i: abs(len(ws) / 2 - i)):
            ln = _lines_at(text, size, brk=i)
            if ln: _CAPS[text] = [(text, size, 1.0, ln)]; return _CAPS[text]
    for size in range(76, 67, -2):
        ln = _lines_at(text, size)
        if len(ln) <= 2: _CAPS[text] = [(text, size, 1.0, ln)]; return _CAPS[text]
    w = text.split(" "); best = None
    for k in range(1, len(w)):
        a, b = " ".join(w[:k]), " ".join(w[k:])
        if a.count("*") % 2: continue
        if _nlines(a, 84) <= 2 and _nlines(b, 84) <= 2:
            sc = abs(len(a) - len(b))
            if best is None or sc < best[0]: best = (sc, a, b)
    a, b = best[1], best[2]; r = len(a.split(" ")) / len(w)
    _CAPS[text] = [(a, 84, r, _lines_at(a, 84)), (b, 84, 1 - r, _lines_at(b, 84))]; return _CAPS[text]

# ---------------- 단어 등장 시각(나레이션 싱크, 2026-12-04) ----------------
_WT = None
def word_starts(key, nwords):
    """_build/word_times.json(word_times.py가 나레이션에서 뽑은 단어별 시작 시각) → 그 대사의 단어 시작 시각 목록. 없거나 단어 수가 다르면 None(예전처럼 고르게)"""
    global _WT
    if _WT is None:
        p = os.path.join(WORK, "word_times.json")
        try: _WT = json.load(open(p, encoding="utf-8"))
        except Exception: _WT = {}
    e = _WT.get(key)
    if not e or len(e["words"]) != nwords: return None
    return [max(0.0, float(w[1]) - 0.03) for w in e["words"]]   # 발음보다 0.03초 먼저 튀기 시작(팝 0.16초가 소리와 같이 커지게)

def kin2(frame, text, t, dd, y, size, lines=None, starts=None):
    if t < 0: return
    words = M.parse(text); f = ImageFont.truetype(M.FXB, size); sp = f.getlength(" ") * SP_K
    if lines is None: lines = _lines_at(text, size)
    n = len(words); step = max(0.06, min(0.32, dd * 0.8 / max(1, n)))
    lh = int(size * LH_K); top = y - lh * len(lines) / 2; idx = 0; d = ImageDraw.Draw(frame)
    for li, ln in enumerate(lines):
        tw = sum(f.getlength(w) for w, _ in ln) + sp * (len(ln) - 1); x = (W - tw) / 2
        for w, k in ln:
            t_on = starts[idx] if starts else idx * step
            u = (t - t_on) / 0.16; idx += 1
            if u < 0: x += f.getlength(w) + sp; continue
            sc = 0.55 + 0.45 * pop(u); fs = ImageFont.truetype(M.FXB, int(size * sc))
            wx = x + (f.getlength(w) - fs.getlength(w)) / 2; wy = top + li * lh + (size - size * sc) / 2
            d.text((wx, wy), w, font=fs, fill=(YELLOW if k else (255, 255, 255)), stroke_width=max(3, int(7 * sc)), stroke_fill=(0, 0, 0))
            x += f.getlength(w) + sp
def caption(fr, text, t, dd, key=None):
    parts = _fit(text); t0 = 0.0
    st_all = word_starts(key, len(M.parse(text))) if key else None; wi = 0
    for i, (txt, size, r, ln) in enumerate(parts):
        nw = len(M.parse(txt)); st = st_all[wi:wi + nw] if st_all else None
        if st: d_ = (st_all[wi + nw] - st[0]) if wi + nw < len(st_all) else dd - st[0]; p0 = st[0]
        else: d_ = dd * r; p0 = t0
        if t < p0 + d_ or i == len(parts) - 1:
            n = len(ln); lh = int(size * LH_K)
            kin2(fr, txt, t - p0, d_, CAP_TOP + lh * n / 2, size, lines=ln, starts=[x - p0 for x in st] if st else None); return
        t0 += d_; wi += nw
_GRAD = None
def cap_shade(fr):
    global _GRAD
    if _GRAD is None:
        y = np.arange(H, dtype=np.float32); a = np.clip(1 - np.abs(y - (CAP_TOP + 110)) / 260, 0, 1) ** 1.5 * 120
        _GRAD = Image.fromarray(np.repeat(np.stack([np.zeros(H), np.zeros(H), np.zeros(H), a], 1)[:, None, :], W, 1).astype(np.uint8), "RGBA")
    fr.alpha_composite(_GRAD)
_WIN = None
def cap_windows():
    global _WIN
    if _WIN is None:
        ks = sorted(T, key=lambda k: T[k]); _WIN = []
        for i, k in enumerate(ks):
            end = T[k] + dur(k) + 0.3
            if i + 1 < len(ks): end = min(end, T[ks[i + 1]] - CAP_GAP)
            if k == C.CLIFF["line2"]: end = min(end, EV["FRZ"] + 0.3)
            _WIN.append((k, T[k], end))
    return _WIN

# ---------------- 그림 칸 ----------------
_rd = None; _frz = {}
def clip_frame(t):
    global _rd
    n = int(t * FPS)
    if _rd is None or n < _rd.i: _rd = M.ClipReader(hook_path())
    fr, _ = _rd.get(n); return fr.copy().convert("RGBA")
def sepia(fr):
    g = np.asarray(fr.convert("L"), np.float32)[..., None] * np.array([1.0, 0.86, 0.62], np.float32)
    return Image.fromarray(g.clip(0, 255).astype(np.uint8)).convert("RGBA")
def tint(fr, col, a):
    if a <= 0: return fr
    return Image.blend(fr.convert("RGB"), Image.new("RGB", (W, H), col), min(1, a)).convert("RGBA")
def shot(b, t):
    """beat 하나: shots=[(그림, z0, z1, cx, cy, 시작비율)] — 시작비율에서 컷/확대 점프"""
    a, e_ = b["start"], b["end"]
    xf_first = XF() > 0 and EV.get("beats") and b is EV["beats"][0]
    if xf_first: a = min(a, EV["HOOK_END"] - XF())             # 훅 영상이 끝나기 전부터 첫 그림이 천천히 움직이며 나타남
    u_all = (t - a) / max(0.1, e_ - a)
    shs = b["shots"]; i = max(j for j, s in enumerate(shs) if s[5] <= u_all or j == 0)
    n, z0, z1, cx, cy, r0 = shs[i]; r1 = shs[i + 1][5] if i + 1 < len(shs) else 1.0
    s0 = a + r0 * (e_ - a); s1 = a + r1 * (e_ - a); u = (t - s0) / max(0.1, s1 - s0)
    kick = 0 if (xf_first and i == 0) else 0.06 * max(0, 1 - (t - s0) / 0.1)
    z = BASE_Z * (z0 + (z1 - z0) * ease(u)) * (1 + kick)
    return cam(img(n), z, cx, cy).convert("RGBA")

def XF():
    """훅 영상 → 첫 그림 겹침 전환 길이(초). ep.py에 HOOK_XF로 바꿀 수 있음(0이면 예전처럼 멈춘 뒤 컷). CARD가 있으면 쓰지 않음 (2026-12-03 사용자 지시)"""
    if getattr(C, "CARD", None): return 0.0
    return float(getattr(C, "HOOK_XF", 0.7))

def draw(t):
    e = EV
    xf = XF() if e.get("beats") else 0.0; xa = e["HOOK_END"] - xf
    if xf > 0 and xa <= t < e["beats"][0]["start"]:
        # 영상이 아직 움직이는 동안 서서히 흐려지고, 첫 그림이 서서히 나타남(겹침 전환). 영상이 끝난 뒤에는 첫 그림만
        im = shot(e["beats"][0], t)
        if t < e["HOOK_END"]:
            cf = clip_frame(min(t, e["HOOK_END"] - 0.05))
            for (a, b_, txt) in C.HOOK.get("bubbles", []):
                if a <= t < b_: bubble(cf, txt, t - a, x=60, y=230)
            fr = Image.blend(cf.convert("RGB"), im.convert("RGB"), ease((t - xa) / xf)).convert("RGBA")
        else:
            fr = im
    elif t < e["HOOK_END"] or (t < e["after_hook"] and not e["beats"]):
        fr = clip_frame(min(t, e["HOOK_END"] - 0.05))
        for (a, b_, txt) in C.HOOK.get("bubbles", []):
            if a <= t < b_: bubble(fr, txt, t - a, x=60, y=230)
        tag(fr, f"EP.{C.EPN}", 110, 120, (20, 20, 20), size=46)
    elif t < e["beats"][0]["start"]:
        if getattr(C, "CARD", None) and t >= e.get("CARD0", 1e9):
            fr = Image.new("RGBA", (W, H), (12, 12, 14, 255)); M.kinetic(fr, C.CARD["text"], t - e["CARD0"], 0.5, y=H / 2, size=100)
        else:
            fr = clip_frame(e["HOOK_END"] - 0.05)
    elif t < e["C0"]:
        b = next((x for x in e["beats"] if x["start"] <= t < x["end"]), e["beats"][-1])
        fr = shot(b, t)
        for (txt, col, x, y, rot, dl) in b.get("tags", []):
            s0 = b["start"] + dl
            if t >= s0: tag(fr, txt, x, y, col, size=60, rot=rot, sc=0.5 + 0.5 * pop((t - s0) / 0.3))
        for bb in e["beats"]:
            if bb.get("fx"):
                k_, lead = bb["fx"]; t0 = (T[bb["key"]] if bb.get("key") else bb["start"]) + lead
                fr = FX.popup(fr, k_, t - t0)
        if b.get("step"):
            s_first = next(x["start"] for x in e["beats"] if x.get("step") == b["step"])
            tag(fr, b["step"], W / 2, 250, GREEN, size=56, sc=0.5 + 0.5 * pop((t - s_first) / 0.3))
    else:
        cl = C.CLIFF; tc = min(t, e["FRZ"]); u = tc - e["C0"]
        z = BASE_Z * (1.0 + 0.10 * ease(u / 4)) * ((1 + 0.22 * ease((tc - e["BUZZ"]) / 0.25)) if tc >= e["BUZZ"] else 1)
        fr = cam(img(cl["img"]), z, cl.get("cx", 0.55), cl.get("cy", 0.47)).convert("RGBA")
        if cl.get("bubble") and u < cl.get("bubble_until", 1.0): bubble(fr, cl["bubble"], u, x=60, y=230)
        if tc >= e["BUZZ"]:
            fr = tint(fr, cl.get("tint", (200, 20, 20)), 0.16 * (0.5 + 0.5 * math.sin((tc - e["BUZZ"]) * 12)))
            dx = 8 * math.sin(tc * 70) * max(0, 1 - (tc - e["BUZZ"]) / 0.5)
            tag(fr, cl["alert"], W / 2 + dx, 330, cl.get("alert_col", RED), size=72, sc=0.5 + 0.5 * pop((tc - e["BUZZ"]) / 0.3))
        if t >= e["FRZ"]:
            if "f" not in _frz: _frz["f"] = sepia(fr) if cl.get("sepia", True) else fr.copy()
            fr = _frz["f"].copy(); k = t - e["FRZ"]
            if k < 0.1: fr = flash(fr, 0.6 * (1 - k / 0.1))
            tag(fr, cl["end1"], W / 2, 1520, (30, 30, 30), size=78, sc=0.5 + 0.5 * pop(k / 0.3))
            if k > 0.8: tag(fr, cl["end2"], W / 2, 1680, TEAL, size=56, sc=0.5 + 0.5 * pop((k - 0.8) / 0.3))
            if k > 1.2:
                f = ImageFont.truetype(M.FXB, 44); s = "LUMIVANI"
                ImageDraw.Draw(fr).text(((W - f.getlength(s)) / 2, 150), s, font=f, fill=TEAL + (int(255 * ease((k - 1.2) / 0.3)),), stroke_width=3, stroke_fill=(0, 0, 0))
    if t >= e["after_hook"] - 0.5 and any(s0 <= t < e0 for _, s0, e0 in cap_windows()): cap_shade(fr)
    for key, t0, t_end in cap_windows():
        if t0 <= t < t_end:
            al = 1 - ease((t - (t_end - CAP_FADE)) / CAP_FADE)
            if al >= 0.999: caption(fr, C.LINES[key], t - t0, dur(key), key)
            else:
                lay = Image.new("RGBA", fr.size, (0, 0, 0, 0)); caption(lay, C.LINES[key], t - t0, dur(key), key)
                lay.putalpha(lay.getchannel("A").point(lambda v: int(v * max(0.0, al)))); fr.alpha_composite(lay)
    return fr.convert("RGB")

def cuts():
    c = []
    for b in EV["beats"]:
        a, e_ = b["start"], b["end"]
        for s in b["shots"]: c.append(a + s[5] * (e_ - a))
    c.append(EV["C0"]); return sorted(set(round(x, 3) for x in c))

# ---------------- 매끈한 효과음 ----------------
def soft_air(d, amp, f0=520, f1=140):
    from scipy.signal import butter, sosfilt
    rng = np.random.default_rng(11); n = int(SR * d); t = np.arange(n) / SR
    x = sosfilt(butter(2, 900, "low", fs=SR, output="sos"), rng.standard_normal(n)).astype(np.float32)
    x /= np.max(np.abs(x)) + 1e-9; env = np.sin(np.pi * t / d) ** 2
    f = f0 + (f1 - f0) * t / d; sw = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    return ((x * 0.65 + sw) * env * amp).astype(np.float32)
def _win(n, a=0.25):
    w = np.ones(n, np.float32); k = max(1, int(n * a)); r = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))).astype(np.float32)
    w[:k] = r; w[-k:] = r[::-1]; return w
def glide(f0, f1, d, amp):
    n = int(SR * d); t = np.arange(n) / SR; f = f0 + (f1 - f0) * (t / d) ** 0.7
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * _win(n, 0.3) * amp).astype(np.float32)
def soft_thump(amp=0.2):
    n = int(SR * 0.45); t = np.arange(n) / SR; f = 95 - 45 * t / 0.45
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    a = int(SR * 0.02); x[:a] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a))); r = int(SR * 0.03); x[-r:] *= np.linspace(1, 0, r)
    return (x * amp).astype(np.float32)
def chime(amp=0.12):
    a, b = glide(880, 900, 0.35, amp), glide(1318, 1330, 0.4, amp * 0.6)   # 길이가 달라 짧은 쪽 뒤를 0으로 채워 더함(2026-11-30 수정)
    return np.pad(a, (0, len(b) - len(a))) + b
def buzz_soft(amp=0.12):
    n = int(SR * 0.45); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 150 * t) + 0.4 * np.sin(2 * np.pi * 300 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * t))
    return (x * _win(n, 0.15) * amp).astype(np.float32)
SND = dict(air=lambda: soft_air(1.0, 0.16), thump=lambda: soft_thump(0.2), chime=chime, buzz=buzz_soft,
           pop=lambda: glide(600, 1000, 0.12, 0.18), yank=lambda: glide(220, 760, 0.55, 0.14) + soft_air(0.55, 0.06, 400, 900))
# 그림 훅용 강한 효과음(2026-12-07 뉴스편 훅 기준 — "확 와닿는" 훅): ep.py HOOK sounds에서 이름으로 씀. 모두 직접 합성
def _zap(d=0.6, amp=0.22):
    rng = np.random.default_rng(5); n = int(SR * d); t = np.arange(n) / SR
    gate = (np.sin(2 * np.pi * 23 * t) > -0.2) * (np.sin(2 * np.pi * 7.5 * t + 1) > -0.6)
    x = (rng.standard_normal(n) * 0.5 + np.sign(np.sin(2 * np.pi * 58 * t)) * 0.35) * gate
    x = x * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.05); return (x / (np.max(np.abs(x)) + 1e-9) * amp).astype(np.float32)
def _alarm(d=0.5, amp=0.08):
    n = int(SR * d); t = np.arange(n) / SR
    return (np.sign(np.sin(2 * np.pi * 880 * t)) * (np.sin(2 * np.pi * 4 * t) > 0) * _win(n, 0.05) * amp).astype(np.float32)
def _slam(amp=0.6):
    rng = np.random.default_rng(9); n = int(SR * 0.9); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (70 * t - 20 * t ** 2)) * np.exp(-t * 5) * 0.7 + rng.standard_normal(n) * np.exp(-t * 40) * 0.35
    ring = (np.sin(2 * np.pi * 523 * t) + 0.6 * np.sin(2 * np.pi * 1307 * t)) * np.exp(-t * 7) * 0.1
    return ((boom + ring) * amp).astype(np.float32)
def _whoosh(d=0.35, amp=0.14):
    rng = np.random.default_rng(4); n = int(SR * d); t = np.arange(n) / SR
    return (rng.standard_normal(n) * (t / d) ** 2 * amp).astype(np.float32)
def _stamp(amp=0.45):
    rng = np.random.default_rng(6); n = int(SR * 0.3); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * (140 * t - 60 * t ** 2)) * np.exp(-t * 16) + rng.standard_normal(n) * np.exp(-t * 120) * 0.3) * amp).astype(np.float32)
def _ding(amp=0.16):
    n = int(SR * 0.45); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 9) + 0.5 * np.sin(2 * np.pi * 2640 * t) * np.exp(-t * 12)) * amp).astype(np.float32)
SND.update(zap=_zap, alarm=_alarm, slam=_slam, whoosh=_whoosh, stamp=_stamp, ding=_ding)
def edge(x, a=0.005, r=0.015):
    x = np.array(x, np.float32, copy=True); na, nr = min(len(x) // 2, int(SR * a)), min(len(x) // 2, int(SR * r))
    if na > 1: x[:na] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, na))).astype(np.float32)
    if nr > 1: x[-nr:] *= np.linspace(1, 0, nr).astype(np.float32)
    return x

# ---------------- 점검(측정) ----------------
def check():
    import soundfile as sf
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", OUT, "-ac", "1", "-ar", "48000", os.path.join(WORK, "chk.wav")], check=True)
    y, sr = sf.read(os.path.join(WORK, "chk.wav")); w = int(0.1 * sr); w2 = int(0.01 * sr)
    rms = [20 * math.log10(np.sqrt(np.mean(y[i:i + w] ** 2)) + 1e-9) for i in range(0, len(y) - w, w)]
    ev = np.array([20 * math.log10(np.sqrt(np.mean(y[i:i + w2] ** 2)) + 1e-9) for i in range(0, len(y) - w2, w2)])
    jumps = [(round(i * 0.01, 2), round(ev[i] - ev[i - 1], 1), round(ev[i], 1)) for i in range(1, len(ev)) if ev[i] - ev[i - 1] > 18 and ev[i] > -30]
    build(); W_ = cap_windows(); nf = int(math.ceil(EV["total"] * FPS))
    both = sum(1 for f in range(nf) if sum(s <= f / FPS < e for _, s, e in W_) > 1)
    cut = [k for k, s, e in W_ if e < s + dur(k)]
    print(f"가장 큰 0.1초 구간 {max(rms):.1f}dB / 10ms +18dB 급상승 {len(jumps)}곳 {jumps[:12]}")
    print(f"자막 2개 동시 프레임 {both} / 말보다 먼저 사라지는 자막 {cut}")


# ---------------- 썸네일(규칙: claude/LUMIVANI_썸네일_규칙_1112.md — 큰 글자 2줄, 둘째 줄 노랑 + 장면) ----------------
def thumb():
    th = C.THUMB; SAFE_TOP, TEXT_H = 240, 330; area_h = H - (SAFE_TOP + TEXT_H)
    if th.get("clip_t") is not None and hook_path():
        src = os.path.join(WORK, "thumb_src.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(th["clip_t"]), "-i", hook_path(), "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos", src], check=True)
        base = Image.open(src).convert("RGB")
    else:
        base = img(th["img"])
    z = th.get("z", 1.2); cw, ch = W / z, area_h / z
    x0 = min(max(th.get("cx", 0.5) * W - cw / 2, 0), W - cw); y0 = min(max(th.get("cy", 0.5) * H - ch / 2, 0), H - ch)
    out = Image.new("RGB", (W, H), (0, 0, 0)); out.paste(base.resize((W, area_h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)), (0, SAFE_TOP + TEXT_H))
    o = out.convert("RGBA"); tag(o, f"EP.{C.EPN}", 140, SAFE_TOP + TEXT_H + 110, (20, 20, 20), size=64); out = o.convert("RGB")
    d = ImageDraw.Draw(out); size = 120; f = ImageFont.truetype(M.FXB, size)
    while max(f.getlength(t) for t in th["lines"]) > W - 70: size -= 2; f = ImageFont.truetype(M.FXB, size)
    lh = int(size * 1.22); y = SAFE_TOP + (TEXT_H - lh * len(th["lines"])) / 2
    for i, t_ in enumerate(th["lines"]): d.text(((W - f.getlength(t_)) / 2, y), t_, font=f, fill=(YELLOW if i == len(th["lines"]) - 1 else (255, 255, 255))); y += lh
    p = os.path.join(FINAL_DIR, f"{EP}_thumb.jpg"); out.save(p, quality=93); print("thumb", p, size)

# ---------------- 메인 ----------------
def main():
    if MODE == "check": check(); return
    if MODE == "thumb": thumb(); return
    ensure_clean_hook()
    total = build(); nf = int(math.ceil(total * FPS)); total = nf / FPS; EV["total"] = total
    print(f"{EP} total {total:.2f}s ({nf} frames)  hook={hook_path()}")
    for k in sorted(T, key=lambda k: T[k]): print(f"  {k} @{T[k]:.2f}+{dur(k):.2f}  {C.LINES[k]}")
    if not AUDIO_ONLY:
        if PREVIEW:
            pdir = os.path.join(EPD, "preview"); os.makedirs(pdir, exist_ok=True)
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
    # ---- 오디오 ----
    import soundfile as sf
    from scipy.signal import resample_poly
    e = EV; track = np.zeros(int(round(total * SR)), np.float32)
    def add(t0, x, g=1.0):
        i0 = int(t0 * SR); x = (x * g)[:max(0, len(track) - i0)]; track[i0:i0 + len(x)] += x
    for k, t0 in T.items(): add(t0, N[k])
    sp = np.concatenate([N[k] for k in T]); pk = np.max(np.abs(track)); track *= 0.89 / pk; sp = sp * (0.89 / pk)
    fx = [(t0, SND[k](), g) for t0, k, g in C.HOOK.get("sounds", [])]
    if getattr(C, "CARD", None): fx.append((e["CARD0"] + 0.05, soft_air(0.85, 0.07, 300, 600), 1.0))
    b0s = round(e["beats"][0]["start"], 3) if e.get("beats") else None
    fx += [(c - 0.08, soft_air(0.28, 0.10, 700, 300), 1.0) for c in cuts() if c > e["after_hook"] - 0.2 and not (XF() > 0 and c == b0s)]
    if XF() > 0 and b0s is not None: fx.append((e["HOOK_END"] - XF(), soft_air(XF() + 0.2, 0.08, 500, 300), 0.8))   # 겹침 전환은 컷 바람 소리 대신 길고 부드러운 소리
    seen = set()
    for b in e["beats"]:
        if b.get("step") and b["step"] not in seen: seen.add(b["step"]); fx.append((b["start"] + 0.05, chime(0.1), 1.0))
        for (_, _, _, _, _, dl) in b.get("tags", []): fx.append((b["start"] + dl, SND["pop"](), 1.0))
    fx += [(e["BUZZ"], buzz_soft(0.12), 1.0), (e["BUZZ"] + 0.3, buzz_soft(0.1), 1.0), (e["FRZ"], soft_thump(0.24), 1.0)]
    for t0, x, g in fx: add(t0, edge(x), g)
    for b in e["beats"]:
        if b.get("fx"):
            k_, lead = b["fx"]; add((T[b["key"]] if b.get("key") else b["start"]) + lead, edge(FX.sfx(SR, k_)), 0.55)
    track = np.clip(track, -0.97, 0.97)
    ndb = 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    bgm = (sorted(glob.glob(os.path.join(EPD, "*bgm.mp3"))) or [None])[0]
    pr = os.path.join(WORK, "bgm_full.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bgm, "-ac", "2", "-ar", "48000", pr], check=True)
    m, _ = sf.read(pr, dtype="float32"); n48 = int(round(total * 48000))
    if len(m) < n48: m = np.concatenate([m] * (n48 // len(m) + 1))
    lb = m[:n48]; gain = (ndb - C.BGM_BELOW_DB) - 20 * math.log10(np.sqrt(np.mean(lb ** 2)) + 1e-9)
    env = np.ones(n48, np.float32); fi_ = int(0.4 * 48000); env[:fi_] = np.linspace(0, 1, fi_)
    bs = int(float(getattr(C, "BGM_START", 0)) * 48000)          # 그림 훅 동안 BGM 없이 효과음만(ep.py BGM_START초부터 들어옴, 2026-12-07)
    if bs > 0: env[:bs] = 0; env[bs:bs + fi_] = np.linspace(0, 1, len(env[bs:bs + fi_]))
    f0 = int(e["BUZZ"] * 48000); f1 = int(e["FRZ"] * 48000); env[f0:f1] = np.linspace(1, 0.35, f1 - f0); env[f1:] = 0
    k_ = int(0.04 * 48000); env[f1 - k_:f1] *= np.linspace(1, 0, k_)
    nar = resample_poly(track, 2, 1).astype(np.float32); nar = np.pad(nar, (0, max(0, n48 - len(nar))))[:n48]
    mixd = nar[:, None] + lb * (10 ** (gain / 20)) * env[:, None]
    p2 = np.max(np.abs(mixd))
    if p2 > 0.98: mixd *= 0.98 / p2
    MIXW = os.path.join(WORK, "mix.wav"); sf.write(MIXW, mixd.astype(np.float32), 48000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", RAW, "-i", MIXW, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    json.dump({"events": {k: v for k, v in EV.items() if k != "beats"}, "lines": {k: [T[k], dur(k), C.LINES[k]] for k in T}},
              open(os.path.join(EPD, "timeline.json"), "w"), indent=1, ensure_ascii=False, default=str)
    print(f"BGM {os.path.basename(bgm)} gain {gain:+.1f} dB / done", OUT)

if __name__ == "__main__":
    main()

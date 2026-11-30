# -*- coding: utf-8 -*-
"""
build_1013_fx.py — 1013-01 「챗봇 vs AI 에이전트」 연출 강화 시험본 (효과음 없음)
build_1013.py와 나레이션·레이아웃·자막·배경음 규칙은 같고, 연출만 바꿈:

  E19 0초부터 움직이는 훅   — 첫 프레임부터 카메라가 다가가고 0.25초 안에 화면이 켜짐, 결과(답 1개 / 계획 3줄 체크)가 1.6초 안에 완성
  E10 프레임 브레이크       — 코드는 있으나 이 편에서는 끔(FRAME_BREAK=False): 모니터 테두리가 얇아 잘린 선처럼 보임
  E16 문장마다 화면 전체 변화 — DIFFERENCE 구간: 문장 1 = 왼쪽(CHATBOT) 칸 확대 → 문장 2 = 오른쪽(AI AGENT) 칸 확대
                              → 끝에서 두 칸 비교 화면(태그 2개)으로 물러남. 약 2~3초마다 구도가 바뀜
  E20 휩 전환               — 칸 사이·구간 사이 빠른 카메라 이동에 이동 방향 모션 블러
  E25 타이핑 노출           — DIFFERENCE 1에서 질문·목표 문장이 입력되듯 한 글자씩
  E21 청록 와이프           — 요약 카드로 넘어갈 때 1회
  E24 종이 카드             — 요약 카드 3줄을 종이 카드 + 테이프, 체크는 도장처럼 찍힘
  E22 주의 강조             — 끔(WARN_BORDER=False): 주황 테두리가 갑자기 나타났다 사라져 어색함
  E23 깊이 패럴랙스         — 넓은 화면(훅·비교·엔딩)에서 벽·책상이 모니터 기준으로 살짝 입체 이동
                              (depth_anything_v2_vits.onnx 필요 — 없으면 이 효과만 빼고 진행)

실행: python build_1013_fx.py  (같은 폴더에 1013-01_base.png·1013-01_on.png, *bgm.mp3, LUMIVANI_background.png)
      깊이 모델: 같은 폴더 또는 ../models 의 depth_anything_v2_vits.onnx  (pip install onnxruntime)
미리보기: PREVIEW="0.3,1.2,5.0" python build_1013_fx.py
결과: 1013-01_final_test.mp4 (기존 1013-01_final.mp4는 그대로 둠)
"""
import os, sys, glob, math, subprocess, json, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(errors="replace")
    except Exception: pass
AUDIO_ONLY = len(sys.argv) > 1 and sys.argv[1].lower() == "audio"
EP = "1013-01"
OUT = os.path.join(HERE, f"{EP}_final_test.mp4")   # 기존 {EP}_final.mp4와 구분
W, H = 1080, 1920
S = W / 720
def P(v): return int(round(v * S))
TOP, AREA_H = P(300), P(772)
AREA_W = W
FPS = 30
TITLE = "CHATBOT VS AI AGENT|3 KEY DIFFERENCES"
ACCENT = (64, 205, 190)
AMBER = (255, 176, 46)
def _find_font(name):
    for d in [HERE, "/usr/share/fonts/opentype/inter", os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"), r"C:\Windows\Fonts"]:
        p = os.path.join(d, name)
        if os.path.exists(p): return p
    raise FileNotFoundError(f"{name} 폰트가 없습니다 — 스크립트와 같은 폴더에 두세요")
FONT_B = _find_font("Inter-Bold.otf")
FONT_XB = _find_font("Inter-ExtraBold.otf")
TTS = os.environ.get("TTS", "kokoro")
if TTS == "kokoro":
    try:
        import kokoro_onnx  # noqa: F401
    except ImportError:
        print("kokoro_onnx 없음 → python -m pip install kokoro-onnx soundfile 로 설치하세요. (TTS=edge로 진행을 시도합니다)")
        TTS = "edge"
VOICE = "af_heart"
EDGE_VOICE = "en-US-AriaNeural"
LEAD, PAUSE = 0.25, 0.65
HOOK_STACK = False
BGM_BELOW_DB = 12.0
BGM_START = 0.0

# ---- 연출 설정 ----
FB_EXT = 90          # E10 프레임 브레이크: 영상 영역 위로 더 그리는 높이(px)
PAR_AMP = 30.0       # E23 패럴랙스 세기(px, 깊이 차 1.0당) — 넓은 화면에서만
BLUR_MIN = 7.0       # E20 이 속도(px/프레임) 이상이면 모션 블러
KW_SIZE = 50         # (미사용) 핵심어 팝 — 사용자 결정으로 제거
WARN_BORDER = False  # E22 주황 테두리 깜빡임 끔 (2026-10-14 사용자 결정)
SHOW_TAGS = False    # 모니터 아래 태그(1 QUESTION 등) 끔 — 자막은 하단 자막만 (2026-10-14 사용자 결정)

# ---------------- 이미지 로드 ----------------
SRC = 2048
UIR = (384, 669, 1670, 1402)
MON_IN = (372, 659, 1682, 1425)
MON_BOX = (296, 583, 1758, 1492)
MON_OUT = (368, 652, 1689, 1444)   # 모니터 바깥 테두리(실측, 2026-10-14) — 프레임 브레이크·깊이 고정 영역
CHIN_Y = 1442
STAR = (1928, 1928, 36)

def _clone_patch(img, cx, cy, r, dx):
    R = r + 14
    ys, xs = np.mgrid[cy - R:cy + R, cx - R:cx + R]
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    a = np.clip((r + 12 - d) / 12, 0, 1)[..., None]
    dst = img[cy - R:cy + R, cx - R:cx + R].astype(np.float32)
    src = img[cy - R:cy + R, cx - R + dx:cx + R + dx].astype(np.float32)
    ring = (d > r + 2) & (d < r + 12)
    src = src + (dst[ring].mean(axis=0) - src[ring].mean(axis=0))
    img[cy - R:cy + R, cx - R:cx + R] = np.clip(src * a + dst * (1 - a), 0, 255).astype(np.uint8)
    return img

def load_images():
    import cv2
    def rd(k):
        im = Image.open(os.path.join(HERE, f"{EP}_{k}.png")).convert("RGB")
        if im.size != (SRC, SRC): im = im.resize((SRC, SRC), Image.Resampling.LANCZOS)
        return np.asarray(im).copy()
    base, on = rd("base"), rd("on")
    base = _clone_patch(base, STAR[0], STAR[1], STAR[2], -110)
    m = np.zeros(base.shape[:2], np.float32)
    x0, y0, x1, y1 = MON_BOX
    m[y0:y1, x0:x1] = 1
    m = cv2.GaussianBlur(m, (0, 0), 18)[..., None]
    on_c = (on * m + base * (1 - m)).astype(np.uint8)
    lum = on.astype(np.float32).mean(axis=2)
    sm = np.zeros(base.shape[:2], np.float32)
    x0, y0, x1, y1 = MON_IN
    sm[y0:y1, x0:x1] = (lum[y0:y1, x0:x1] > 120) * 255.0
    sm = cv2.GaussianBlur(sm, (0, 0), 1.0)
    return {"base": Image.fromarray(base), "on": Image.fromarray(on_c)}, Image.fromarray(sm.astype(np.uint8), "L"), base

def load_depth(base):
    """E23: 깊이 지도(0=멀리, 1=가까이). 모니터는 한 평면으로 고정 → 모니터·화면 UI는 흔들리지 않고 주변만 입체 이동."""
    cands = [os.environ.get("DEPTH_MODEL", ""), os.path.join(HERE, "depth_anything_v2_vits.onnx"),
             os.path.join(HERE, "..", "models", "depth_anything_v2_vits.onnx")]
    path = next((c for c in cands if c and os.path.exists(c)), None)
    if not path:
        print("※ 깊이 모델(depth_anything_v2_vits.onnx)이 없어 E23 패럴랙스는 빼고 만듭니다")
        return None, 0.0
    try:
        import onnxruntime as ort
    except ImportError:
        print("※ onnxruntime 없음(python -m pip install onnxruntime) — E23 패럴랙스는 빼고 만듭니다")
        return None, 0.0
    import cv2
    sess = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
    inp = cv2.resize(base, (518, 518), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    inp = ((inp - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = sess.run(None, {sess.get_inputs()[0].name: inp})[0].squeeze().astype(np.float32)
    d = cv2.resize(d, (SRC, SRC), interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    d = cv2.GaussianBlur(d, (0, 0), 10)
    x0, y0, x1, y1 = MON_IN
    dmon = float(np.median(d[y0:y1, x0:x1]))
    m = np.zeros_like(d); x0, y0, x1, y1 = MON_OUT
    m[y0:y1, x0:x1] = 1.0
    m = cv2.GaussianBlur(m, (0, 0), 6)
    m = np.maximum(m, (np.pad(np.ones((y1 - y0, x1 - x0), np.float32), ((y0, SRC - y1), (x0, SRC - x1)))))
    d = d * (1 - m) + dmon * m
    print(f"깊이 지도 준비 완료 (모니터 깊이 {dmon:.2f})")
    return d.astype(np.float32), dmon

IMG, SCRMASK, BASE_NP = load_images()
DEPTH, DMON = load_depth(BASE_NP)

# ---------------- 나레이션 ----------------
SCRIPT = {
    "hook":  [("A chatbot answers. An AI agent acts.", "A chatbot *answers*. An AI agent *acts*."),
              ("Here are 3 key differences.", "Here are *3 key differences*.")],
    "s1":    [("First, a chatbot answers one question at a time.", "A chatbot answers *one question* at a time."),
              ("An agent takes a goal and plans the steps.", "An agent takes *a goal* and *plans the steps*.")],
    "s2":    [("Second, a chatbot replies in the chat.", "A chatbot replies *in the chat*."),
              ("An agent can use tools, like email and calendar.", "An agent can *use tools*, like email and calendar.")],
    "s3":    [("Third, a chatbot stops after each reply.", "A chatbot *stops* after each reply."),
              ("An agent can keep working, step by step.", "An agent can *keep working*, step by step.")],
    "sum":   [("A goal.", None), ("Tools.", None), ("Many steps.", None)],
    "end":   [("Agents can still make mistakes, so check their work.",
               "Agents can still *make mistakes*, so *check their work*.")],
    "cta":   [("Save this for later.", "*Save this* for later.")],
}
ORDER = ["hook", "s1", "s2", "s3", "sum", "end", "cta"]
SEG_LEAD = {"hook": 0.0, "s1": 0.15, "s2": 0.15, "s3": 0.15, "sum": 0.45, "end": 0.4, "cta": 0.0}
SEG_PAUSE = {"sum": 0.4}
SEG_EXTRA = {"s1": 0.35, "s2": 0.35, "s3": 0.30}   # 구간 끝 두 칸 비교 화면(태그 없이 결과만)   # E16: 구간 끝 '두 칸 비교' 화면을 볼 시간
TAIL = 1.6

def _edge_say(txt, path_wav):
    import asyncio, edge_tts
    mp3 = path_wav[:-4] + ".mp3"
    async def go(): await edge_tts.Communicate(txt, EDGE_VOICE).save(mp3)
    asyncio.run(go())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "24000", path_wav], check=True)

def tts_all():
    import soundfile as sf
    if TTS == "kokoro":
        from kokoro_onnx import Kokoro
        kdir = os.environ.get("KOKORO_DIR", HERE)
        if not os.path.exists(os.path.join(kdir, "kokoro-v1.0.onnx")):
            kdir = os.path.join(HERE, "..", "kokoro")
        k = Kokoro(os.path.join(kdir, "kokoro-v1.0.onnx"), os.path.join(kdir, "voices-v1.0.bin"))
    clips = {}
    os.makedirs(os.path.join(HERE, "narr"), exist_ok=True)
    for seg in ORDER:
        for i, (txt, _) in enumerate(SCRIPT[seg]):
            if TTS == "kokoro":
                s, sr = k.create(txt, voice=VOICE, speed=1.0, lang="en-us")
            else:
                tmpw = os.path.join(HERE, "narr", f"_{seg}_{i}.wav")
                _edge_say(txt, tmpw)
                s, sr = sf.read(tmpw, dtype="float32")
            s = np.asarray(s, dtype=np.float32)
            idx = np.where(np.abs(s) > 0.01)[0]
            s = s[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
            sf.write(os.path.join(HERE, "narr", f"{seg}_{i}.wav"), s, sr)
            clips[(seg, i)] = (s, sr)
    return clips

def load_clips():
    import soundfile as sf
    clips = {}
    for seg in ORDER:
        for i in range(len(SCRIPT[seg])):
            p = os.path.join(HERE, "narr", f"{seg}_{i}.wav")
            if not os.path.exists(p): return None
            s, sr = sf.read(p, dtype="float32"); clips[(seg, i)] = (s, sr)
    return clips

# ---------------- 타임라인 ----------------
def build_timeline(clips):
    t = LEAD
    segs, lines = {}, []
    for seg in ORDER:
        t += SEG_LEAD[seg]
        seg_start = 0.0 if seg == "hook" else t - SEG_LEAD[seg]
        L = []
        for i, (txt, cap) in enumerate(SCRIPT[seg]):
            s, sr = clips[(seg, i)]
            d = len(s) / sr
            L.append({"seg": seg, "i": i, "start": t, "dur": d, "cap": cap, "txt": txt})
            t += d + SEG_PAUSE.get(seg, PAUSE)
        t += SEG_EXTRA.get(seg, 0.0)
        segs[seg] = {"start": seg_start, "lines": L}
        lines += L
    total = lines[-1]["start"] + lines[-1]["dur"] + TAIL
    for a, b in zip(ORDER, ORDER[1:]):
        segs[a]["end"] = segs[b]["start"]
    segs[ORDER[-1]]["end"] = total
    return segs, lines, total

# ---------------- 카메라 (원본 2048 좌표) ----------------
ASP = AREA_W / AREA_H
def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def clamp01(x): return min(1.0, max(0.0, x))
def ease_out(x): x = clamp01(x); return 1 - (1 - x) ** 3
def ease_whip(x):
    x = clamp01(x)
    return 16 * x ** 5 if x < 0.5 else 1 - (-2 * x + 2) ** 5 / 2
EASES = {"lin": clamp01, "fast": ease, "out": ease_out, "whip": ease_whip}

def rect_of(cam):
    cx, cy, h = cam
    w = h * ASP
    x0, y0 = cx - w / 2, cy - h / 2
    x0 = min(max(0, x0), SRC - w); y0 = min(max(0, y0), SRC - h)
    return (x0, y0, x0 + w, y0 + h)

def ext_rect(cam, ext):
    x0, y0, x1, y1 = rect_of(cam)
    s = AREA_W / (x1 - x0)
    return (x0, max(0.0, y0 - ext / s), x1, y1)

def lerp_cam(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k,
            math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * k))

def view_r(img_key, r, size):
    return IMG[img_key].resize(size, Image.Resampling.LANCZOS, box=r)

def blend(a, b, k):
    if k <= 0: return a
    if k >= 1: return b
    return Image.blend(a, b, k)

SW, SH = UIR[2] - UIR[0], UIR[3] - UIR[1]
def cam_screen(frac, top_px):
    vw = SW / frac
    h = vw / ASP
    s = AREA_W / vw
    y0 = UIR[1] - top_px / s
    return ((UIR[0] + UIR[2]) / 2, y0 + h / 2, h)

FULL_PUSH = (1024, 1030, 1900)
HOOK0 = cam_screen(0.80, 230)                    # E19: 첫 프레임 — 이미 다가가는 중
FRAME_BREAK = False  # E10: 1013 장면은 모니터 테두리가 얇아(4px) 바를 넘어도 잘린 선처럼 보여 끔 — 물체가 튀어나오는 장면(C편 소품 등)에서 켬
FB_A, FB_B = (cam_screen(1.06, -40), cam_screen(1.07, -50)) if FRAME_BREAK else (cam_screen(0.88, 175), cam_screen(0.905, 168))
HW_A, HW_B = cam_screen(0.90, 170), cam_screen(0.925, 165)
BOTH_A, BOTH_B = cam_screen(0.94, 150), cam_screen(0.965, 150)
END_A, END_B = cam_screen(0.86, 124), cam_screen(0.90, 118)

# ---------------- 화면 UI (화면 폭 = 1000단위) ----------------
UW = 1600
UH = int(round(UW * SH / SW))
PX = UW / 1000
UNITS_H = UH / PX

SCREEN_BG = (240, 243, 245)
TXT = (28, 33, 38)
MUTED = (122, 131, 140)
LINE = (220, 226, 230)
SOFT = (240, 243, 245)
USERB = (52, 60, 68)
TEAL_D = (18, 138, 126)
TEAL_L = (226, 246, 243)
GRAYBAR = (196, 204, 211)
WHITE = (255, 255, 255)
INK = (12, 20, 22)

PAD, GAP = 12, 12
LP = (PAD, PAD, 500 - GAP / 2, UNITS_H - PAD)
RP = (500 + GAP / 2, PAD, 1000 - PAD, UNITS_H - PAD)

def cam_panel(side, frac, top_px):
    """E16: 한쪽 칸이 영상 폭의 frac만큼 차게 확대. 칸 윗변이 top_px — 위쪽 줄은 배지·핵심어 자리."""
    box = LP if side == "L" else RP
    u = SW / 1000
    px0, px1 = UIR[0] + box[0] * u, UIR[0] + box[2] * u
    py0 = UIR[1] + box[1] * u
    vw = (px1 - px0) / frac
    h = vw / ASP
    s = AREA_W / vw
    return ((px0 + px1) / 2, py0 - top_px / s + h / 2, h)
PL_A, PL_B = cam_panel("L", 0.60, 150), cam_panel("L", 0.615, 150)
PR_A, PR_B = cam_panel("R", 0.60, 150), cam_panel("R", 0.615, 150)

_fc = {}
def F(path, size):
    key = (path, int(size))
    if key not in _fc: _fc[key] = ImageFont.truetype(path, max(6, int(size)))
    return _fc[key]

def mix(c, bg, a):
    a = clamp01(a)
    return tuple(int(round(bg[i] + (c[i] - bg[i]) * a)) for i in range(3))

class Cv:
    def __init__(self, w_u, h_u, k=PX, bg=(0, 0, 0, 0)):
        self.k = k
        self.img = Image.new("RGBA", (int(round(w_u * k)), int(round(h_u * k))), bg)
        self.d = ImageDraw.Draw(self.img)
    def p(self, v): return v * self.k
    def rr(self, x0, y0, x1, y1, r, fill=None, outline=None, width=0):
        self.d.rounded_rectangle((self.p(x0), self.p(y0), self.p(x1), self.p(y1)), radius=self.p(r),
                                 fill=fill, outline=outline, width=max(0, int(round(self.p(width)))))
    def circ(self, cx, cy, r, fill=None, outline=None, width=0):
        self.d.ellipse((self.p(cx - r), self.p(cy - r), self.p(cx + r), self.p(cy + r)), fill=fill, outline=outline,
                       width=max(0, int(round(self.p(width)))))
    def text(self, x, y, s, size, fill, bold=False, anchor="la"):
        self.d.text((self.p(x), self.p(y)), s, font=F(FONT_XB if bold else FONT_B, self.p(size)), fill=fill, anchor=anchor)
    def tlen(self, s, size, bold=False):
        return F(FONT_XB if bold else FONT_B, self.p(size)).getlength(s) / self.k
    def line(self, pts, fill, width):
        self.d.line([(self.p(x), self.p(y)) for x, y in pts], fill=fill, width=max(1, int(round(self.p(width)))), joint="curve")

def icon_calendar(c, cx, cy, s, col):
    w, h = s * 1.0, s * 0.86
    top = cy - h / 2 + s * 0.08
    c.rr(cx - w / 2, top, cx + w / 2, cy + h / 2 + s * 0.08, s * 0.16, outline=col, width=s * 0.11)
    c.line([(cx - w / 2 + s * 0.06, top + s * 0.3), (cx + w / 2 - s * 0.06, top + s * 0.3)], col, s * 0.1)
    for dx in (-0.24, 0.24):
        c.line([(cx + s * dx, top - s * 0.12), (cx + s * dx, top + s * 0.1)], col, s * 0.11)
    for dx in (-0.24, 0.02):
        c.rr(cx + s * dx, top + s * 0.46, cx + s * dx + s * 0.2, top + s * 0.66, s * 0.04, fill=col)

def icon_mail(c, cx, cy, s, col):
    w, h = s * 1.1, s * 0.78
    c.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, s * 0.14, outline=col, width=s * 0.11)
    c.line([(cx - w / 2 + s * 0.1, cy - h / 2 + s * 0.14), (cx, cy + s * 0.08), (cx + w / 2 - s * 0.1, cy - h / 2 + s * 0.14)], col, s * 0.1)

def icon_file(c, cx, cy, s, col):
    w, h = s * 0.8, s * 1.0
    c.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, s * 0.12, outline=col, width=s * 0.11)
    for i, k in enumerate((0.9, 0.9, 0.55)):
        y = cy - h * 0.22 + i * h * 0.22
        c.line([(cx - w * 0.26, y), (cx - w * 0.26 + w * 0.52 * k, y)], col, s * 0.09)

def check_mark(c, cx, cy, r, col):
    c.line([(cx - 0.44 * r, cy + 0.03 * r), (cx - 0.12 * r, cy + 0.36 * r), (cx + 0.46 * r, cy - 0.32 * r)], col, 0.26 * r)

def step_circle(c, cx, cy, r, n, k, bg, a=1.0):
    if k <= 0:
        c.circ(cx, cy, r, fill=bg, outline=mix(GRAYBAR, bg, a), width=r * 0.17)
        c.text(cx, cy, str(n), r * 1.15, mix(MUTED, bg, a), bold=True, anchor="mm")
    else:
        rr_ = r * (1 + 0.16 * math.sin(math.pi * clamp01(k)))
        c.circ(cx, cy, rr_, fill=mix(ACCENT, bg, a * (0.35 + 0.65 * k)))
        if k > 0.35: check_mark(c, cx, cy, rr_, mix(INK, ACCENT, clamp01((k - 0.35) / 0.4)))

TOOLS = [("Calendar", icon_calendar), ("Email", icon_mail), ("Files", icon_file)]
def tool_tile(c, x, y, w, h, i, appear, lit, bg=WHITE):
    name, icon = TOOLS[i]
    bump = 0.05 * math.sin(math.pi * clamp01(lit)) if 0 < lit < 1 else 0.0
    gx, gy = w * bump / 2, h * bump / 2
    fill = mix(mix(ACCENT, SOFT, lit), bg, appear)
    col = mix(mix(INK, MUTED, lit), bg, appear)
    c.rr(x - gx, y - gy, x + w + gx, y + h + gy, 16, fill=fill)
    icon(c, x + w / 2, y + h * 0.36, 30, col)
    c.text(x + w / 2, y + h * 0.78, name, 21, col, bold=True, anchor="mm")

Q_TXT, A_TXT = "When can we meet?", "Try Tuesday at 2 PM."
GOAL_TXT = "Set up the team meeting"
STEPS = ["Check calendars", "Pick a time", "Draft invites"]
ROW_Y0, ROW_DY, ROW_H = 192, 58, 50
TILE_Y, TILE_H = 374, 84
PROG_Y = 478

def panel_frame(c, box, label, dot, hl, hl_col):
    x0, y0, x1, y1 = box
    c.rr(x0, y0, x1, y1, 18, fill=WHITE, outline=mix(hl_col, LINE, hl), width=2.5 + 3.0 * hl)
    c.circ(x0 + 34, y0 + 33, 10, fill=dot)
    c.text(x0 + 56, y0 + 34, label, 30, TXT, bold=True, anchor="lm")
    c.line([(x0 + 3, y0 + 66), (x1 - 3, y0 + 66)], LINE, 2.5)

def dim_panel(c, box, k):
    if k <= 0: return
    ov = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((c.p(box[0]), c.p(box[1]), c.p(box[2]), c.p(box[3])), radius=c.p(18),
                                         fill=(16, 20, 24, int(255 * 0.52 * k)))
    c.img.alpha_composite(ov)

def draw_left(c, st):
    x0, y0, x1, y1 = LP
    panel_frame(c, LP, "CHATBOT", GRAYBAR, st["l_hl"], TXT)
    a = st["l_q"]
    if a > 0:
        bw = c.tlen(Q_TXT, 33) + 56; by = 96 + 12 * (1 - a)
        c.rr(x1 - 22 - bw, by, x1 - 22, by + 64, 30, fill=mix(USERB, WHITE, a))
        c.text(x1 - 22 - bw + 28, by + 33, Q_TXT, 33, WHITE, anchor="lm")
    a = st["l_a"]
    if a > 0:
        bw = c.tlen(A_TXT, 33) + 56; by = 176 + 12 * (1 - a)
        c.rr(x0 + 22, by, x0 + 22 + bw, by + 64, 30, fill=mix(SOFT, WHITE, a))
        c.text(x0 + 22 + 28, by + 33, A_TXT, 33, mix(TXT, WHITE, a), anchor="lm")
    a = st["l_wait"]
    if a > 0:
        for i in range(3):
            c.circ(x0 + 40 + i * 20, 276, 5.5, fill=mix(GRAYBAR, WHITE, a))
        c.text(x0 + 100, 277, "Waiting for your next message", 23, mix(MUTED, WHITE, a), anchor="lm")
    iy = y1 - 76
    typing = st["l_type"]
    c.rr(x0 + 20, iy, x1 - 20, iy + 58, 29, fill=WHITE, outline=mix(ACCENT, LINE, 1.0 if typing > 0 else 0.0), width=2.5)
    if typing > 0:      # E25: 질문이 한 글자씩 입력됨
        n = int(round(len(Q_TXT) * clamp01(typing)))
        c.text(x0 + 46, iy + 30, Q_TXT[:n], 27, TXT, anchor="lm")
        cx_ = x0 + 46 + c.tlen(Q_TXT[:n], 27) + 4
        c.line([(cx_, iy + 15), (cx_, iy + 43)], TXT, 3.5)
        send_col = ACCENT if typing >= 1 else GRAYBAR
    else:
        c.text(x0 + 52, iy + 30, "Message", 25, MUTED, anchor="lm")
        send_col = GRAYBAR
    c.circ(x1 - 50, iy + 29, 20, fill=send_col)
    c.line([(x1 - 50, iy + 39), (x1 - 50, iy + 20)], WHITE, 4.5)
    c.line([(x1 - 59, iy + 28), (x1 - 50, iy + 19), (x1 - 41, iy + 28)], WHITE, 4.5)
    if st["l_caret"] > 0 and typing <= 0:
        c.line([(x0 + 42, iy + 15), (x0 + 42, iy + 43)], mix(TXT, WHITE, st["l_caret"]), 3.5)
    dim_panel(c, LP, st["l_dim"])

def draw_right(c, st):
    x0, y0, x1, y1 = RP
    panel_frame(c, RP, "AI AGENT", ACCENT, st["r_hl"], ACCENT)
    a = st["r_goal"]
    if a > 0:
        gy = 92 + 12 * (1 - a)
        c.rr(x0 + 18, gy, x1 - 18, gy + 84, 16, fill=mix(TEAL_L, WHITE, a))
        c.text(x0 + 38, gy + 12, "GOAL", 21, mix(TEAL_D, WHITE, a), bold=True)
        gt = st["r_gtype"]
        n = int(round(len(GOAL_TXT) * clamp01(gt)))
        c.text(x0 + 38, gy + 40, GOAL_TXT[:n], 30, mix(TXT, WHITE, a))
        if gt < 1:      # E25: 목표가 한 글자씩 입력됨
            cx_ = x0 + 38 + c.tlen(GOAL_TXT[:n], 30) + 4
            c.line([(cx_, gy + 42), (cx_, gy + 72)], TEAL_D, 3.5)
    for i, name in enumerate(STEPS):
        a = st["r_rows"][i]
        if a <= 0: continue
        ry = ROW_Y0 + i * ROW_DY + 10 * (1 - a)
        k = st["r_chk"][i]
        c.rr(x0 + 18, ry, x1 - 18, ry + ROW_H, 14, fill=mix(mix(TEAL_L, SOFT, 0.55 * k), WHITE, a))
        rowbg = mix(mix(TEAL_L, SOFT, 0.55 * k), WHITE, a)
        step_circle(c, x0 + 50, ry + ROW_H / 2, 16, i + 1, k, rowbg, a)
        c.text(x0 + 80, ry + ROW_H / 2 + 1, name, 30, mix(TXT, rowbg, a), anchor="lm")
    low = 1 - ease(st["r_review"] * 2)
    a = st["r_tools"] * low
    if a > 0:
        tw = (x1 - x0 - 36 - 24) / 3
        for i in range(3):
            tool_tile(c, x0 + 18 + i * (tw + 12), TILE_Y + 10 * (1 - st["r_tools"]), tw, TILE_H, i, a, st["r_lit"][i])
    a = st["r_prog"] * low
    if a > 0:
        c.rr(x0 + 18, PROG_Y, x1 - 18, PROG_Y + 12, 6, fill=mix(LINE, WHITE, a))
        pv = st["r_pval"]
        if pv > 0.01:
            c.rr(x0 + 18, PROG_Y, x0 + 18 + (x1 - x0 - 36) * pv, PROG_Y + 12, 6, fill=mix(ACCENT, WHITE, a))
        d = st["r_done"]
        if d < 1: c.text(x0 + 20, PROG_Y + 24, "Working…", 24, mix(MUTED, WHITE, a * (1 - d)))
        if d > 0: c.text(x0 + 20, PROG_Y + 24, "3 steps done", 24, mix(TEAL_D, WHITE, a * d), bold=True)
    a = ease(st["r_review"] * 2 - 1)
    if a > 0:
        cy0 = 374 + 10 * (1 - a)
        c.rr(x0 + 18, cy0, x1 - 18, cy0 + 172, 18, fill=WHITE, outline=mix(ACCENT, WHITE, a), width=4)
        c.text(x0 + 40, cy0 + 18, "REVIEW BEFORE SENDING", 21, mix(TEAL_D, WHITE, a), bold=True)
        c.text(x0 + 40, cy0 + 52, "Team meeting · Tue 2:00 PM", 27, mix(TXT, WHITE, a))
        by = cy0 + 104
        c.rr(x0 + 40, by, x0 + 40 + 170, by + 48, 24, fill=mix(ACCENT, WHITE, a))
        c.text(x0 + 40 + 85, by + 25, "Approve", 25, mix(INK, WHITE, a), bold=True, anchor="mm")
        c.rr(x0 + 224, by, x0 + 224 + 110, by + 48, 24, fill=WHITE, outline=mix(GRAYBAR, WHITE, a), width=3)
        c.text(x0 + 224 + 55, by + 25, "Edit", 25, mix(TXT, WHITE, a), bold=True, anchor="mm")
    dim_panel(c, RP, st["r_dim"])

ST0 = {"l_q": 0.0, "l_a": 0.0, "l_wait": 0.0, "l_caret": 0.0, "l_dim": 0.0, "l_hl": 0.0, "l_type": 0.0,
       "r_goal": 0.0, "r_gtype": 1.0, "r_rows": (0.0, 0.0, 0.0), "r_chk": (0.0, 0.0, 0.0), "r_tools": 0.0, "r_lit": (0.0, 0.0, 0.0),
       "r_prog": 0.0, "r_pval": 0.0, "r_done": 0.0, "r_review": 0.0, "r_dim": 0.0, "r_hl": 0.0}

_ui_cache = {}
def ui_canvas(st):
    key = tuple((k, tuple(round(x, 3) for x in v) if isinstance(v, tuple) else round(v, 3)) for k, v in sorted(st.items()))
    if key in _ui_cache: return _ui_cache[key]
    c = Cv(1000, UNITS_H, bg=SCREEN_BG + (255,))
    draw_left(c, st); draw_right(c, st)
    im = c.img.convert("RGB")
    if len(_ui_cache) > 48: _ui_cache.clear()
    _ui_cache[key] = im
    return im

def composite_screen(area, r, ui, alpha):
    """UI를 모니터 화면 자리에 붙임. r = 캔버스가 덮는 원본 영역(x0,y0,x1,y1)."""
    if alpha <= 0: return area
    CW, CH = area.size
    x0, y0, x1, y1 = r
    s = CW / (x1 - x0)
    sx0, sy0 = (UIR[0] - x0) * s, (UIR[1] - y0) * s
    sx1, sy1 = (UIR[2] - x0) * s, (UIR[3] - y0) * s
    vx0, vy0 = max(0, int(math.floor(sx0))), max(0, int(math.floor(sy0)))
    vx1, vy1 = min(CW, int(math.ceil(sx1))), min(CH, int(math.ceil(sy1)))
    if vx1 <= vx0 or vy1 <= vy0: return area
    fx = UW / (sx1 - sx0); fy = UH / (sy1 - sy0)
    box = (max(0.0, (vx0 - sx0) * fx), max(0.0, (vy0 - sy0) * fy),
           min(float(UW), (vx1 - sx0) * fx), min(float(UH), (vy1 - sy0) * fy))
    piece = ui.resize((vx1 - vx0, vy1 - vy0), Image.Resampling.LANCZOS, box=box)
    m = SCRMASK.resize((CW, CH), Image.Resampling.LANCZOS, box=(x0, y0, x1, y1)).crop((vx0, vy0, vx1, vy1))
    if alpha < 1: m = m.point(lambda v: int(v * alpha))
    area = area.convert("RGB")
    area.paste(piece, (vx0, vy0), m)
    return area

# ---------------- 연출 효과 ----------------
_grid = {}
def _xy(w, h):
    if (w, h) not in _grid:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        _grid[(w, h)] = (xx, yy)
    return _grid[(w, h)]

def parallax(fr, r, t):
    """E23: 넓은 화면에서만. 모니터 깊이를 기준(0 이동)으로 벽·책상이 반대 방향으로 조금씩."""
    if DEPTH is None: return fr
    x0, y0, x1, y1 = r
    w = clamp01(((x1 - x0) - 1150) / 150)
    a = PAR_AMP * w * math.sin(2 * math.pi * t / 7.0)
    if abs(a) < 0.3: return fr
    import cv2
    CW, CH = fr.size
    sx, sy = (x1 - x0) / CW, (y1 - y0) / CH
    xx, yy = _xy(CW, CH)
    dc = cv2.remap(DEPTH, (xx * sx + x0).astype(np.float32), (yy * sy + y0).astype(np.float32), cv2.INTER_LINEAR)   # 캔버스 위치의 깊이
    dx = (dc - DMON) * a
    arr = np.asarray(fr.convert("RGB"))
    out = cv2.remap(arr, xx + dx, yy + 0.3 * dx, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(out)

def screen_pos(cam):
    x0, y0, x1, y1 = rect_of(cam); s = AREA_W / (x1 - x0)
    return np.array([((UIR[0] + UIR[2]) / 2 - x0) * s, ((UIR[1] + UIR[3]) / 2 - y0) * s])

def motion_blur(fr, v):
    """E20: 카메라가 빠르게 움직이는 프레임에 이동 방향 블러."""
    L = float(np.hypot(v[0], v[1]))
    if L < BLUR_MIN: return fr
    import cv2
    ux, uy = v / L
    L = min(L, 56.0) * 0.85
    n = int(min(11, max(4, L / 6)))
    arr = np.asarray(fr.convert("RGB")).astype(np.float32)
    acc = np.zeros_like(arr)
    for i in range(n):
        o = (i / (n - 1) - 0.5) * L
        Mt = np.float32([[1, 0, ux * o], [0, 1, uy * o]])
        acc += cv2.warpAffine(arr, Mt, (arr.shape[1], arr.shape[0]), borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(np.clip(acc / n, 0, 255).astype(np.uint8))

# ---------------- 그래픽 요소 ----------------
def font(path, size): return ImageFont.truetype(path, size)

def parse_marked(text):
    words, cur, run, acc = [], [], "", False
    for ch in text:
        if ch == "*":
            if run: cur.append((run, acc)); run = ""
            acc = not acc
        elif ch == " ":
            if run: cur.append((run, acc)); run = ""
            if cur: words.append(cur); cur = []
        else:
            run += ch
    if run: cur.append((run, acc))
    if cur: words.append(cur)
    return words

def word_w(wd, f): return sum(f.getlength(t) for t, _ in wd)
def line_w(ws, f): return sum(word_w(w, f) for w in ws) + f.getlength(" ") * (len(ws) - 1)

def layout_lines(text, f, maxw):
    lines, cur = [], []
    for wd in parse_marked(text):
        trial = cur + [wd]
        if cur and line_w(trial, f) > maxw:
            lines.append(cur); cur = [wd]
        else:
            cur = trial
    if cur: lines.append(cur)
    return lines

def caption_img(lines_text, size=P(42), maxw=P(620)):
    f = font(FONT_B, size)
    all_lines = []
    for t in lines_text:
        all_lines += layout_lines(t, f, maxw)
    lh = int(size * 1.28)
    padx, pady = P(26), P(16)
    tw = max(line_w(l, f) for l in all_lines)
    bw, bh = int(tw + padx * 2), lh * len(all_lines) + pady * 2
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(18), fill=(10, 12, 14, 185))
    sp = f.getlength(" ")
    for li, l in enumerate(all_lines):
        x = (bw - line_w(l, f)) / 2
        y = pady + li * lh + (lh - size) / 2 - size * 0.12
        for wd in l:
            for t, acc in wd:
                d.text((x, y), t, font=f, fill=ACCENT + (255,) if acc else (255, 255, 255, 255))
                x += f.getlength(t)
            x += sp
    return im

def badge_img(n, word="DIFFERENCE"):
    f = font(FONT_XB, P(30)); txt = f"{word} {n}"; tw = f.getlength(txt)
    f2 = font(FONT_B, P(26)); t2 = " / 3"; tw2 = f2.getlength(t2)
    bw, bh = int(tw + tw2 + P(40)), P(54)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(27), fill=ACCENT + (255,))
    d.text((P(20), P(9)), txt, font=f, fill=(12, 20, 22, 255))
    d.text((P(20) + tw, P(13)), t2, font=f2, fill=(12, 20, 22, 200))
    return im

def tag_img(txt, accent):
    f = font(FONT_XB, P(28))
    tw = f.getlength(txt)
    bw, bh = int(tw + P(36)), P(50)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if accent:
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(12), fill=ACCENT + (255,))
        col = (12, 20, 22, 255)
    else:
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=P(12), fill=(20, 22, 24, 225),
                            outline=(255, 255, 255, 150), width=P(2))
        col = (255, 255, 255, 255)
    d.text((P(18), P(9)), txt, font=f, fill=col)
    return im

def warn_icon(size, col):
    s = size * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(s / 2, s * 0.06), (s * 0.96, s * 0.9), (s * 0.04, s * 0.9)], fill=col + (255,))
    d.rounded_rectangle((s * 0.455, s * 0.33, s * 0.545, s * 0.66), radius=s * 0.04, fill=(12, 16, 18, 255))
    d.ellipse((s * 0.45, s * 0.72, s * 0.55, s * 0.82), fill=(12, 16, 18, 255))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def kw_img(text, col, size=P(KW_SIZE)):
    """E17: 큰 핵심어 — 굵은 대문자, 어두운 외곽선 + 그림자(어떤 배경에서도 읽히게)."""
    f = font(FONT_XB, size)
    t = text.upper()
    icon = warn_icon(int(size * 0.95), col) if col == AMBER else None
    gap = int(size * 0.25) if icon else 0
    tw = int(f.getlength(t)) + (icon.size[0] + gap if icon else 0)
    pad = int(size * 0.35)
    bw, bh = tw + pad * 2, int(size * 1.35) + pad * 2
    base = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    x = pad
    if icon:
        base.alpha_composite(icon, (x, int(pad + size * 0.22)))
        x += icon.size[0] + gap
    d.text((x, pad), t, font=f, fill=col + (255,), stroke_width=max(2, int(size * 0.09)), stroke_fill=(10, 14, 16, 255))
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sh.putalpha(base.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(size * 0.12))
    out = Image.new("RGBA", base.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, int(size * 0.06)))
    out.alpha_composite(base)
    return out

def paste_alpha(dst, src, xy, alpha):
    if alpha <= 0: return
    if alpha < 1:
        src = src.copy()
        src.putalpha(src.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(src, (int(round(xy[0])), int(round(xy[1]))))

# ---------------- 고정 바 ----------------
def make_bars():
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(frame)
    if "|" in TITLE:
        lines = [l.strip() for l in TITLE.split("|")]
    else:
        f = font(FONT_XB, P(66)); lines, cur = [], ""
        for w in TITLE.split(" "):
            t = (cur + " " + w).strip()
            if f.getlength(t) > P(640) and cur: lines.append(cur); cur = w
            else: cur = t
        lines.append(cur)
    size = 66
    while size > 40 and max(font(FONT_XB, P(size)).getlength(l) for l in lines) > P(640): size -= 1
    f = font(FONT_XB, P(size))
    lh = int(P(size) * 1.18)
    y = (TOP - lh * len(lines)) / 2 + P(6)
    title_bottom = 0
    for l in lines:
        d.text(((W - f.getlength(l)) / 2, y), l, font=f, fill=(255, 255, 255, 255)); y += lh
        title_bottom = y
    bh = H - (TOP + AREA_H)
    lp = os.path.join(HERE, "LUMIVANI_background.png")
    if os.path.exists(lp):
        logo = Image.open(lp).convert("RGB")
        lw, lh2 = logo.size
        ch = lw * bh / W
        cy = lh2 * 0.517
        crop = logo.crop((0, int(cy - ch / 2), lw, int(cy + ch / 2))).resize((W, bh), Image.Resampling.LANCZOS)
        frame.paste(crop, (0, TOP + AREA_H))
    else:
        print("⚠ LUMIVANI_background.png 없음 — 임시 로고 바로 만듭니다(검토용)")
        fl = font(FONT_XB, P(40)); t = "LUMIVANI"
        d.text(((W - fl.getlength(t)) / 2, TOP + AREA_H + bh / 2 - P(26)), t, font=fl, fill=ACCENT + (255,))
    print(f"제목 글자 아래끝 y≈{title_bottom:.0f} / 프레임 브레이크 시작 y={TOP - FB_EXT}")
    return frame

# ---------------- 요약 카드 (E24 종이 카드) ----------------
SUM_ROWS = ["Takes a goal, plans the steps", "Uses tools, not just chat", "Keeps working, step by step"]
PAPER = (247, 244, 236)

def sum_thumbs(size):
    k = size[0] / 184
    out = []
    c = Cv(184, 138, k, WHITE + (255,))
    c.rr(12, 12, 172, 46, 9, fill=TEAL_L); c.text(22, 29, "GOAL", 17, TEAL_D, bold=True, anchor="lm")
    for i in range(3):
        y = 58 + i * 25
        c.rr(12, y, 172, y + 20, 7, fill=SOFT)
        c.circ(25, y + 10, 6.5, fill=WHITE, outline=GRAYBAR, width=1.6)
        c.rr(40, y + 7, 40 + (112, 84, 100)[i], y + 13, 3, fill=GRAYBAR)
    out.append(c.img.convert("RGB"))
    c = Cv(184, 138, k, WHITE + (255,))
    for i, x in enumerate((14, 98)):
        c.rr(x, 24, x + 72, 114, 13, fill=ACCENT)
        TOOLS[i][1](c, x + 36, 58, 30, INK)
        c.text(x + 36, 96, TOOLS[i][0], 14, INK, bold=True, anchor="mm")
    out.append(c.img.convert("RGB"))
    c = Cv(184, 138, k, WHITE + (255,))
    c.rr(36, 53, 148, 59, 3, fill=ACCENT)
    for i in range(3):
        cx = 36 + i * 56
        c.circ(cx, 56, 19, fill=ACCENT); check_mark(c, cx, 56, 19, INK)
    c.rr(22, 100, 162, 110, 5, fill=ACCENT)
    out.append(c.img.convert("RGB"))
    return [t.resize(size, Image.Resampling.LANCZOS) if t.size != size else t for t in out]

ROT = (-1.4, 0.9, -0.7)
def make_card(bg_src):
    bg = bg_src.filter(ImageFilter.GaussianBlur(P(14)))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (8, 10, 12)), 0.72).convert("RGBA")
    d = ImageDraw.Draw(bg)
    ft = font(FONT_XB, P(44))
    t1, t2 = "Chatbot vs AI agent", "3 key differences"
    d.text(((AREA_W - ft.getlength(t1)) / 2, P(54)), t1, font=ft, fill=(255, 255, 255, 255))
    d.text(((AREA_W - ft.getlength(t2)) / 2, P(106)), t2, font=ft, fill=ACCENT + (255,))
    rows = []
    fr = font(FONT_B, P(32))
    for i, (txt, th) in enumerate(zip(SUM_ROWS, sum_thumbs((P(176), P(132))))):
        pw, ph = P(660), P(168)
        row = Image.new("RGBA", (pw + P(40), ph + P(40)), (0, 0, 0, 0))
        rd = ImageDraw.Draw(row)
        ox, oy = P(20), P(20)
        sh = Image.new("RGBA", row.size, (0, 0, 0, 0))     # 종이 그림자
        ImageDraw.Draw(sh).rounded_rectangle((ox + P(4), oy + P(8), ox + pw + P(4), oy + ph + P(8)), radius=P(10), fill=(0, 0, 0, 120))
        row.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(8))))
        rd.rounded_rectangle((ox, oy, ox + pw, oy + ph), radius=P(10), fill=PAPER + (255,))
        m = Image.new("L", th.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, th.size[0] - 1, th.size[1] - 1), P(10), fill=255)
        row.paste(th, (ox + P(18), oy + P(18)), m)
        ImageDraw.Draw(row).rounded_rectangle((ox + P(18), oy + P(18), ox + P(18) + th.size[0], oy + P(18) + th.size[1]),
                                              radius=P(10), outline=(214, 208, 196, 255), width=P(2))
        rd.ellipse((ox + P(214), oy + P(64), ox + P(254), oy + P(104)), fill=ACCENT + (255,))
        num = f"{i + 1}"; fnum = font(FONT_XB, P(30))
        rd.text((ox + P(234) - fnum.getlength(num) / 2, oy + P(64)), num, font=fnum, fill=(12, 20, 22, 255))
        words, lines, cur = txt.split(" "), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if fr.getlength(t) > P(290) and cur: lines.append(cur); cur = w
            else: cur = t
        lines.append(cur)
        yy = oy + P(84 - len(lines) * 21 - 4)
        for l in lines:
            rd.text((ox + P(270), yy), l, font=fr, fill=TXT + (255,)); yy += P(42)
        tape = Image.new("RGBA", (P(120), P(34)), (232, 222, 190, 190))   # 테이프
        tape = tape.rotate(-4 + 3 * i, expand=True, resample=Image.Resampling.BICUBIC)
        row.alpha_composite(tape, (ox + pw // 2 - tape.size[0] // 2, oy - P(14)))
        rows.append(row.rotate(ROT[i], expand=False, resample=Image.Resampling.BICUBIC))
    return bg, rows

def stamp_img(size=P(74)):
    """E24: 체크를 도장처럼 — 청록 테두리 원 + 체크, 살짝 기울어짐."""
    s = size * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((s * 0.04, s * 0.04, s * 0.96, s * 0.96), outline=ACCENT + (255,), width=int(s * 0.08))
    d.ellipse((s * 0.17, s * 0.17, s * 0.83, s * 0.83), fill=ACCENT + (235,))
    d.line([(s * 0.32, s * 0.52), (s * 0.45, s * 0.65), (s * 0.70, s * 0.37)], fill=(12, 20, 22, 255), width=int(s * 0.09), joint="curve")
    return im.rotate(-12, resample=Image.Resampling.BICUBIC).resize((size, size), Image.Resampling.LANCZOS)

def find_bgm():
    c = sorted(glob.glob(os.path.join(HERE, "*bgm.mp3")))
    if c: return c[0]
    others = sorted(glob.glob(os.path.join(HERE, "*.mp3")))
    pref = [p for p in others if any(k in os.path.basename(p).lower() for k in ("bgm", "driving", "mixkit"))]
    pick = pref[0] if pref else (others[0] if len(others) == 1 else None)
    if pick: print(f"※ 이름이 bgm.mp3로 끝나는 파일이 없어 '{os.path.basename(pick)}' 을 배경음으로 씁니다")
    return pick

# ---------------- 렌더 ----------------
def main():
    clips = load_clips() if (os.environ.get("PREVIEW") or AUDIO_ONLY) else None
    if clips is None: clips = tts_all()
    segs, lines, total = build_timeline(clips)
    print(f"total {total:.2f}s (TTS={TTS})")
    bars = make_bars()
    stamp = stamp_img()
    badges = {s: badge_img(n) for n, s in [(1, "s1"), (2, "s2"), (3, "s3")]}
    TAGS = {"s1": ("1 QUESTION", "GOAL → PLAN"), "s2": ("CHAT ONLY", "USES TOOLS"), "s3": ("STOPS", "KEEPS WORKING")}
    tags = {(s, side): tag_img(t, side == "R") for s, pair in TAGS.items() for side, t in zip("LR", pair)}
    tags[("end", "R")] = tag_img("YOU CHECK", True)
    cap_cache = {}

    def L(seg, i): return segs[seg]["lines"][i]
    def l1(seg): return L(seg, 0)["start"]
    def l2(seg): return L(seg, 1)["start"]
    def l2e(seg): return L(seg, 1)["start"] + L(seg, 1)["dur"]

    # ---- 카메라 키프레임 (E19·E10·E16·E20) ----
    K = [(0.0, HOOK0, "lin"), (0.55, FB_A, "out"), (l2("hook") - 0.25, FB_B, "lin"),
         (l2("hook") + 0.30, HW_A, "fast"), (segs["hook"]["end"], HW_B, "lin")]
    for s in ("s1", "s2", "s3"):
        t0, t1 = segs[s]["start"], segs[s]["end"]
        m = l2(s) - 0.25
        ce = l2e(s) - 0.20
        K += [(t0 + 0.32, PL_A, "whip"), (m, PL_B, "lin"), (m + 0.42, PR_A, "whip"),
              (ce, PR_B, "lin"), (ce + 0.42, BOTH_A, "fast"), (t1, BOTH_B, "lin")]
    K += [(segs["end"]["start"], END_A, "fast"), (segs["cta"]["end"], END_B, "lin")]

    def cam_at(t):
        if t <= K[0][0]: return K[0][1]
        for (ta, ca, _), (tb, cb, mode) in zip(K, K[1:]):
            if ta <= t < tb:
                return lerp_cam(ca, cb, EASES[mode]((t - ta) / max(1e-6, tb - ta)))
        return K[-1][1]

    def state_at(t):
        st = dict(ST0)
        seg = next((s for s in ORDER if segs[s]["start"] <= t < segs[s]["end"]), "cta")
        if seg == "hook":     # E19: 결과가 1.6초 안에 완성
            st["l_q"] = ease((t - 0.30) / 0.20); st["l_a"] = ease((t - 0.62) / 0.22)
            st["r_goal"] = ease((t - 0.36) / 0.20)
            st["r_rows"] = tuple(ease((t - (0.52 + 0.12 * i)) / 0.18) for i in range(3))
            st["r_chk"] = tuple(ease((t - (1.00 + 0.24 * i)) / 0.22) for i in range(3))
            return st
        st["l_q"] = st["l_a"] = st["r_goal"] = 1.0
        a = l1("s1")          # DIFFERENCE 1 문장 1: 질문 타이핑(E25) → 보내기 → 답
        if t < l2("s1"):
            ty0, ty1 = a + 0.05, a + 0.85
            st["l_type"] = clamp01((t - ty0) / (ty1 - ty0)) if ty0 <= t < ty1 + 0.15 else 0.0
            st["l_q"] = ease((t - (ty1 + 0.15)) / 0.22); st["l_a"] = ease((t - (ty1 + 0.70)) / 0.25)
        g0 = l2("s1") + 0.10  # 문장 2: 목표 타이핑(E25) → 계획 3줄
        if t < g0 + 0.85: st["r_gtype"] = clamp01((t - g0) / 0.85) if t >= g0 else 1.0
        if l2("s1") - 0.3 <= t < g0: st["r_gtype"] = 0.0
        a = g0 + 0.95
        st["r_rows"] = tuple(ease((t - (a + 0.32 * i)) / 0.22) for i in range(3))
        b = l2("s2") + 0.20
        st["r_tools"] = ease((t - b) / 0.3)
        st["r_lit"] = tuple(ease((t - (b + 0.70 + 0.60 * i)) / 0.28) for i in range(3))
        w = l1("s3") + 0.50
        st["l_wait"] = ease((t - w) / 0.3)
        if t >= w: st["l_caret"] = 1.0 if int((t - w) * 2.4) % 2 == 0 else 0.0
        c = l2("s3") + 0.10
        st["r_prog"] = ease((t - c) / 0.25)
        st["r_chk"] = tuple(ease((t - (c + 0.40 + 0.60 * i)) / 0.25) for i in range(3))
        st["r_pval"] = sum(ease((t - (c + 0.25 + 0.60 * i)) / 0.5) for i in range(3)) / 3
        st["r_done"] = ease((t - (c + 1.85)) / 0.25)
        e = segs["end"]["start"] + 0.45
        st["r_review"] = ease((t - e) / 0.7)
        if seg in ("s1", "s2", "s3"):   # 비교 화면에서는 두 칸 모두 밝게
            t0, t1, m = segs[seg]["start"], segs[seg]["end"], l2(seg) - 0.15
            ce = l2e(seg) - 0.20
            left_on = ease((t - (t0 + 0.30)) / 0.3) * (1 - ease((t - (m - 0.3)) / 0.3))
            right_on = ease((t - m) / 0.3) * (1 - ease((t - ce) / 0.3))
            st["r_dim"], st["l_hl"] = left_on, left_on
            st["l_dim"], st["r_hl"] = right_on, right_on
        return st

    def ui_for(seg, t):
        if seg == "s1":
            k = ease((t - (segs["s1"]["start"] + 0.10)) / 0.35)
            if k < 1: return Image.blend(ui_canvas(state_at(segs["hook"]["end"] - 1e-3)), ui_canvas(state_at(t)), k)
        return ui_canvas(state_at(t))

    def put_tag(fr, r, im, side, a):
        if a <= 0: return
        x0, y0, x1, y1 = r; s = AREA_W / (x1 - x0)
        box = LP if side == "L" else RP
        cx = (UIR[0] + (box[0] + box[2]) / 2 / 1000 * SW - x0) * s
        y = (CHIN_Y + 22 - y0) * s
        x = min(max(P(10), cx - im.size[0] / 2), AREA_W - P(10) - im.size[0])
        paste_alpha(fr, im, (x, y), a)

    def scene(seg, t, ext=0, blur=True):
        """영상 영역(+위로 ext px) 캔버스: 배경·화면 UI·패럴랙스·모션 블러·태그."""
        cam = cam_at(t)
        r = ext_rect(cam, ext)
        size = (AREA_W, AREA_H + ext)
        if seg == "hook":
            k_on = ease(t / 0.25)
            fr = blend(view_r("base", r, size), view_r("on", r, size), k_on)
            fr = composite_screen(fr, r, ui_for(seg, t), k_on)
        else:
            fr = composite_screen(view_r("on", r, size), r, ui_for(seg, t), 1.0)
        fr = parallax(fr, r, t)
        if blur and t >= 1.0 / FPS:
            fr = motion_blur(fr, screen_pos(cam) - screen_pos(cam_at(t - 1.0 / FPS)))
        fr = fr.convert("RGBA")
        for tg in [g for g in (seg, PREV_SEG.get(seg)) if SHOW_TAGS and g in TAGS]:   # 태그: 비교 화면 내내 + 다음 구간으로 넘어가는 동안 서서히 사라짐
            for j, side in enumerate("LR"):
                put_tag(fr, r, tags[(tg, side)], side, tag_alpha(tg, t, j))
        if SHOW_TAGS and seg in ("end", "cta"):
            put_tag(fr, r, tags[("end", "R")], "R", ease((t - (segs["end"]["start"] + 1.0)) / 0.3))
        return fr, r

    PREV_SEG = {"s2": "s1", "s3": "s2"}
    def tag_alpha(seg, t, j):
        on = l2e(seg) + 0.10 + 0.10 * j
        return ease((t - on) / 0.22) * (1 - ease((t - (segs[seg]["end"] - 0.05)) / 0.30))

    s3_last = scene("s3", segs["s3"]["end"] - 1e-3, blur=False)[0]
    card_bg, card_rows = make_card(s3_last.convert("RGB"))

    def caption_for(t):
        out = []
        for seg in ORDER:
            Sg = segs[seg]
            if not (Sg["start"] <= t < Sg["end"]) or seg == "sum": continue
            LL = Sg["lines"]
            for j, l in enumerate(LL):
                st = max(l["start"] - 0.08, Sg["start"])
                en = LL[j + 1]["start"] - 0.08 if j + 1 < len(LL) else Sg["end"]
                if st <= t < en:
                    a = min(ease((t - st) / 0.15), 1 - ease((t - (en - 0.15)) / 0.15) if j + 1 < len(LL) else (1.0 if seg == "cta" else 1 - ease((t - (en - 0.22)) / 0.2)))
                    out.append(((l["cap"],), a, seg))
        return out

    # ---- E17 핵심어: 말하는 순간(문장 안 글자 위치로 추정) ----
    KW = []
    for l in lines:
        if not l["cap"]: continue
        phrases = re.findall(r"\*(.+?)\*", l["cap"])
        for ph in phrases:
            low = l["txt"].lower(); i = low.find(ph.lower())
            frac = (i / max(1, len(low))) if i >= 0 else 0.3
            KW.append({"text": ph, "seg": l["seg"], "on": l["start"] + l["dur"] * frac - 0.05,
                       "off": l["start"] + l["dur"] + 0.25,
                       "col": AMBER if ph.lower() == "make mistakes" else ACCENT})
    for a, b in zip(KW, KW[1:]):
        if b["on"] < a["off"]: a["off"] = b["on"]
    kw_cache = {}
    def kw_now(t):
        for k in KW:
            if k["on"] <= t < k["off"]: return k
        return None

    WARN = next((k for k in KW if k["col"] == AMBER), None)

    def paste_kw(area, k, t, r, seg):
        key = (k["text"], k["col"])
        if key not in kw_cache: kw_cache[key] = kw_img(k["text"], k["col"])
        im = kw_cache[key]
        x0, y0, x1, y1 = r; s = AREA_W / (x1 - x0)
        if seg in ("s1", "s2", "s3"):       # 배지 오른쪽 빈 줄
            bx = P(26) + badges[seg].size[0] + P(14)
            reg = (bx, AREA_W - P(12)); cy = P(22) + P(27)
        elif seg == "hook":                 # 모니터 아래 책상 자리(자막 위)
            chin = (CHIN_Y - y0) * s + P(14)
            reg = (P(12), AREA_W - P(12)); cy = (chin + (AREA_H - P(40) - P(84))) / 2
        else:                               # 엔딩·저장 유도: 모니터 위
            reg = (P(12), AREA_W - P(12)); cy = P(42)
        maxw = reg[1] - reg[0]
        kk = (t - k["on"]) / 0.22
        sc = 0.80 + 0.20 * ease(kk) + 0.10 * math.sin(math.pi * clamp01(kk))
        fit = min(1.0, maxw / im.size[0])
        sc *= fit
        a = ease(kk * 2.2) * (1 - ease((t - (k["off"] - 0.15)) / 0.15))
        if a <= 0: return
        w_, h_ = max(2, int(im.size[0] * sc)), max(2, int(im.size[1] * sc))
        imr = im.resize((w_, h_), Image.Resampling.LANCZOS)
        x = (reg[0] + reg[1]) / 2 - w_ / 2
        paste_alpha(area, imr, (x, cy - h_ / 2), a)

    def warn_border(area, t):
        """E22: 'make mistakes'에서 주황 테두리 2번 깜빡임."""
        if not WARN_BORDER or not WARN: return
        u = (t - WARN["on"]) / 1.2
        if not (0 <= u < 1): return
        a = abs(math.sin(2 * math.pi * u)) * (1 - u * 0.4)
        ov = Image.new("RGBA", area.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((P(5), P(5), area.size[0] - P(5), area.size[1] - P(5)), radius=P(22),
                                             outline=AMBER + (int(255 * a),), width=P(7))
        area.alpha_composite(ov)

    def sum_frame(t):
        Sg = segs["sum"]
        p = (t - Sg["start"]) / 0.56          # E21: 청록 와이프 (덮기 0~0.5 → 걷기 0.5~1)
        area = (s3_last if p < 0.5 else card_bg).copy()
        if p >= 0.5:
            for i, row in enumerate(card_rows):
                on = ease((t - (Sg["lines"][i]["start"] - 0.05)) / 0.25)
                y = P(196 + i * 186) - P(20)
                paste_alpha(area, row, (P(30) - P(20), y), 0.55 + 0.45 * on)
                if on > 0:             # E24: 도장 쾅
                    kk = clamp01((t - (Sg["lines"][i]["start"] - 0.05)) / 0.18)
                    sc = 1.55 - 0.55 * ease(kk)
                    cs = stamp.resize((max(2, int(stamp.size[0] * sc)), max(2, int(stamp.size[1] * sc))), Image.Resampling.LANCZOS)
                    paste_alpha(area, cs, (P(30 + 660 - 52) - cs.size[0] / 2, y + P(20) + P(84) - cs.size[1] / 2), ease(kk * 1.6))
        if p < 1:
            q = ease(p * 2) if p < 0.5 else ease((p - 0.5) * 2)
            ov = Image.new("RGBA", area.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            sk = P(90)
            if p < 0.5:   # 왼쪽부터 덮음
                fx = -sk + (AREA_W + 2 * sk) * q
                d.polygon([(0, 0), (fx + sk, 0), (fx, AREA_H), (0, AREA_H)], fill=ACCENT + (255,))
            else:         # 왼쪽부터 걷힘
                fx = -sk + (AREA_W + 2 * sk) * q
                d.polygon([(fx + sk, 0), (AREA_W, 0), (AREA_W, AREA_H), (fx, AREA_H)], fill=ACCENT + (255,))
            area.alpha_composite(ov)
        return area

    raw = os.path.join(HERE, "video_noaudio_fx.mp4")
    def mon_mask(r, size):
        x0, y0, x1, y1 = r; s = size[0] / (x1 - x0)
        m = Image.new("L", size, 0)
        ImageDraw.Draw(m).rounded_rectangle(((MON_OUT[0] - x0) * s, (MON_OUT[1] - y0) * s, (MON_OUT[2] - x0) * s, (MON_OUT[3] - y0) * s),
                                            radius=max(1, int(6 * s)), fill=255)
        return m.filter(ImageFilter.GaussianBlur(1.2))

    def render(t):
        seg = next((s for s in ORDER if segs[s]["start"] <= t < segs[s]["end"]), "cta")
        over = None
        if seg == "hook":
            cv, r = scene(seg, t, ext=FB_EXT if FRAME_BREAK else 0)
            fbx = FB_EXT if FRAME_BREAK else 0
            area = cv.crop((0, fbx, AREA_W, fbx + AREA_H))
            if FRAME_BREAK:
                m = mon_mask(r, cv.size).crop((0, 0, AREA_W, FB_EXT))
                if m.getbbox(): over = (cv.crop((0, 0, AREA_W, FB_EXT)), m)
            r_area = rect_of(cam_at(t))
        elif seg in ("s1", "s2", "s3"):
            area, r_area = scene(seg, t)
        elif seg == "sum":
            area = sum_frame(t); r_area = rect_of(cam_at(t))
        else:
            area, r_area = scene(seg, t)
            ck = ease((t - segs["end"]["start"]) / 0.5)
            if ck < 1:
                if "card_end" not in cap_cache: cap_cache["card_end"] = sum_frame(segs["sum"]["end"] - 1e-3)
                area = Image.blend(cap_cache["card_end"], area, ck)
            warn_border(area, t)
        for s in ("s1", "s2", "s3"):
            Sg = segs[s]
            if seg != "sum" and Sg["start"] <= t < Sg["end"] + 0.3:
                a = ease((t - Sg["start"]) / 0.3) * (1 - ease((t - Sg["end"]) / 0.3))
                paste_alpha(area, badges[s], (P(26), P(22)), a)
        for texts, a, sg in caption_for(t):
            if texts not in cap_cache: cap_cache[texts] = caption_img(list(texts))
            ci = cap_cache[texts]
            y = AREA_H - P(40) - ci.size[1]
            paste_alpha(area, ci, ((AREA_W - ci.size[0]) / 2, y), a)
        frame = bars.copy()
        frame.paste(area.convert("RGB"), (0, TOP))
        if over:            # E10: 모니터 윗부분이 바 위로
            sh = Image.new("RGBA", (AREA_W, FB_EXT), (0, 0, 0, 0))
            sh.putalpha(over[1].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.5)))
            frame.alpha_composite(sh, (0, TOP - FB_EXT + 6))
            frame.paste(over[0].convert("RGB"), (0, TOP - FB_EXT), over[1])
        return frame.convert("RGB")

    if os.environ.get("PREVIEW"):
        os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
        for ts in os.environ["PREVIEW"].split(","):
            render(float(ts)).save(os.path.join(HERE, "preview", f"t{float(ts):05.2f}.png"))
        json.dump({k: {"start": v["start"], "end": v["end"], "lines": [l["start"] for l in v["lines"]],
                       "durs": [l["dur"] for l in v["lines"]]} for k, v in segs.items()},
                  open(os.path.join(HERE, "preview", "segs.json"), "w"), indent=1)
        print("preview saved"); return
    if AUDIO_ONLY and os.path.exists(raw):
        print("소리만 다시 섞습니다")
    else:
        n_frames = int(math.ceil(total * FPS))
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                               "-b:v", "10M", "-maxrate", "14M", "-bufsize", "20M",
                               "-pix_fmt", "yuv420p", "-profile:v", "high", raw], stdin=subprocess.PIPE)
        import time
        t_start = time.time()
        for fi in range(n_frames):
            ff.stdin.write(render(fi / FPS).tobytes())
            if fi % 60 == 0 or fi == n_frames - 1:
                el = time.time() - t_start
                left = el / (fi + 1) * (n_frames - fi - 1)
                print(f"  렌더 {fi + 1}/{n_frames} 프레임 ({(fi + 1) / n_frames * 100:.0f}%) — 남은 시간 약 {left / 60:.1f}분", flush=True)
        ff.stdin.close(); ff.wait()

    import soundfile as sf
    sr = 24000
    narr = np.zeros(int((total + 0.5) * sr), dtype=np.float32)
    speech = []
    for l in lines:
        s, _ = clips[(l["seg"], l["i"])]
        i0 = int(l["start"] * sr)
        narr[i0:i0 + len(s)] += s
        speech.append(s)
    peak = np.max(np.abs(narr)); narr *= 0.89 / peak
    sf.write(os.path.join(HERE, "narration_fx.wav"), narr, sr)
    sp = np.concatenate(speech) * (0.89 / peak)
    narr_db = 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    bgm = find_bgm()
    if bgm:
        tmp = os.path.join(HERE, "bgm_probe.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(BGM_START), "-i", bgm, "-t", str(total), "-ac", "1", "-ar", str(sr), tmp], check=True)
        b, _ = sf.read(tmp)
        bgm_db = 20 * math.log10(np.sqrt(np.mean(b ** 2)) + 1e-9)
        gain = (narr_db - BGM_BELOW_DB) - bgm_db
        fo = total - 1.5
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", os.path.join(HERE, "narration_fx.wav"),
                        "-ss", str(BGM_START), "-i", bgm, "-filter_complex",
                        f"[1:a]aresample=48000,apad[n];[2:a]aresample=48000,atrim=0:{total:.3f},volume={gain:.2f}dB,"
                        f"afade=t=in:st=0:d=0.3,afade=t=out:st={fo:.3f}:d=1.5[b];"
                        f"[n][b]amix=inputs=2:normalize=0:duration=shortest,atrim=0:{total:.3f}[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", OUT], check=True)
    else:
        print("⚠ 배경음 mp3 없음 — 나레이션만 넣습니다(검토용)")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", os.path.join(HERE, "narration_fx.wav"),
                        "-filter_complex", f"[1:a]aresample=48000,apad,atrim=0:{total:.3f}[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", OUT], check=True)
    print("done", OUT)

if __name__ == "__main__":
    main()

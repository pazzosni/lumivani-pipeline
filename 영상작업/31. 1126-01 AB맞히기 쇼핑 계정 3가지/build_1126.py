# -*- coding: utf-8 -*-
"""
build_1126.py — LUMIVANI 숏폼 1126-01 「A/B 맞히기: 쇼핑 계정 3가지」 조립 스크립트
(1112-01과 같은 정보 3가지, 이번 주 컨셉 비교 3편째 — 연출 기법: A/B 맞히기(끝에 공개))

구성: 라운드 3개 × [그림 칸을 좌우로 나눔(A | B) → "누가 털릴까?" → 3·2·1 → 공개(털린 쪽 빨강·흔들림 HACKED / 안전한 쪽 SAFE)
                  → 안전한 쪽 그림을 크게 보여 주며 이유 2줄 + 아이콘 연출(라운드마다 다름)]
      → 끝: "몇 개 맞혔어?" + 요약 3줄 + 점수 댓글·공유 한 줄
 · 정답 위치를 A·B·A로 섞어 "늘 A"라는 패턴이 보이지 않게
 · 라운드 2는 공개 순간 그림이 결과 장면으로 바뀜(B: 연기 손이 선물을 낚아챔 hcu / A: 연기 손이 방패에 튕김 s1c)
그림: 22번 편(1112-01) 그림 재사용(반짝이 표시는 wm_clean으로 지움) / 화면 배치·자막·바니 립싱크는 29번 편 build_1124.py
사용법 (편 폴더): PREVIEW="0.5,4.0,6.0" python3 build_1126.py / CHUNK="0,200" python3 build_1126.py → 조각 이어 붙인 뒤 python3 build_1126.py audio
"""
import os, sys, glob, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)
P29 = os.path.join(UP, "29. 1124-01 바니 잔소리 쇼핑 계정 3가지")
sys.path.insert(0, P29); sys.path.insert(0, UP)
import build_1124 as B
import make_demos as MD
sys.path.insert(0, HERE); import icon_fx_1126 as FX
from build_1124 import ease, pop, paste_alpha, whip, W, H, FPS, TOP, AREA_H, SUB_TOP, SUB_BOT, CAP_X

EP = "1126-01"
AUDIO_ONLY = B.AUDIO_ONLY; PREVIEW = B.PREVIEW
FINAL_DIR = os.path.join(HERE, "final"); os.makedirs(FINAL_DIR, exist_ok=True)
OUT = os.path.join(FINAL_DIR, f"{EP}_final.mp4")
WORK = os.path.join(HERE, "_build"); os.makedirs(WORK, exist_ok=True)
RAW = os.path.join(WORK, "video_noaudio.mp4"); NARR_WAV = os.path.join(WORK, "narration.wav")
B.WORK = WORK

B.TITLE = [("WHICH CAT", False), ("GETS HACKED?", True)]
B.SUMMARY = ["A password per store", "Two-step login", "Type the address yourself"]
LINES = [
    ("r1", 0.05, "One of these cats gets *hacked.* Which one?"),
    ("r1", 0,    "*A!* One password opened *every store.*"),
    ("r1", 0,    "B has a *different password* for each one."),
    ("r1", 0,    "A *password manager* remembers them all."),
    ("r2", 0,    "Round two. Who gets *hacked* now?"),
    ("r2", 0,    "*B!* A stolen password was all it took."),
    ("r2", 0,    "A turned on *two-step login.*"),
    ("r2", 0,    "No *code*, no entry. The thief is stuck."),
    ("r3", 0,    "Last one. A Black Friday deal text. *A or B?*"),
    ("r3", 0,    "*A!* It tapped the *deal link.*"),
    ("r3", 0,    "Fake deals pile up during *big sales.*"),
    ("r3", 0,    "B typed the store's address *by hand.*"),
    ("end", 0,   "How many did you *get right?*"),
    ("end", 0,   "Comment your *score*, and send this to someone who shops online."),
]
B.LINES = LINES
GAP = 0.30
BGM_BELOW_DB = 12.0          # 3번 driving-ambition (기본 12)
COUNT_STEP = 0.5             # 3·2·1 한 칸
ROUNDS = [  # A·B 그림, 정답(털린 쪽), 공개 뒤 바뀌는 그림
    dict(A=("s2a", 0.56, 0.52, 0.80), B=("s2b", 0.56, 0.52, 0.80), bad="A"),
    dict(A=("s1b", 0.58, 0.50, 1.0), B=("s1a", 0.58, 0.50, 1.0), bad="B", after=dict(A=("s1c", 0.52, 0.50, 1.0), B=("hcu", 0.56, 0.50, 1.0))),
    dict(A=("s3a", 0.47, 0.52, 0.82), B=("s3c", 0.52, 0.52, 0.95), bad="A"),
]
ICONS = {2: ("slots", 0.25), 7: ("gate", 0.05), 10: ("tear", 0.05)}   # 대사 번호: (연출, 대사 시작 뒤 몇 초에)
ICON_SFX_GAIN = 0.55
PW, DIV = 537, 6             # 왼쪽 칸 폭, 가운데 구분선

# ---------------- 타임라인 ----------------
EV = {}
def build_timeline(narr):
    d = lambda i: len(narr[i][0]) / narr[i][1]
    st = {}; rs = []; t = 0.0
    for r in range(3):
        q = 4 * r; R0 = t
        st[q] = R0 + (LINES[0][1] if r == 0 else 0.25)
        c0 = st[q] + d(q) + 0.15; rev = c0 + 3 * COUNT_STEP
        st[q + 1] = rev + 0.35
        st[q + 2] = st[q + 1] + d(q + 1) + 0.35
        st[q + 3] = st[q + 2] + d(q + 2) + GAP
        t = st[q + 3] + d(q + 3) + 0.4
        rs.append(dict(start=R0, c0=c0, rev=rev, split_end=st[q + 2] - 0.1, end=t))
    E = t
    st[12] = E + 0.25; st[13] = st[12] + d(12) + 0.3
    total = st[13] + d(13) + 1.0
    EV.update(rounds=rs, E=E, total=total)
    segs = [dict(id=f"r{k + 1}", start=rs[k]["start"], end=rs[k]["end"], trans=("whip" if k else "cut")) for k in range(3)]
    segs.append(dict(id="end", start=E, end=total, trans="whip"))
    lines = [dict(i=i, seg=s, start=st[i], dur=d(i), cap=c) for i, (s, _, c) in enumerate(LINES)]
    return segs, lines, total

# ---------------- 그림 ----------------
def pane(n, z=1.0, cx=0.5, cy=0.52):
    im = B.pic(n); cw, ch = 700 / z, 1421 / z
    x0 = min(max(cx * im.width - cw / 2, 0), im.width - cw); y0 = min(max(cy * im.height - ch / 2, 0), im.height - ch)
    return im.resize((PW, AREA_H), Image.Resampling.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGB")
def hacked(im, k):
    a = np.asarray(im, np.float32); g = a.mean(2, keepdims=True) * 0.55 + np.array([105, 0, 0], np.float32)
    return Image.fromarray((a * (1 - k) + g * k).clip(0, 255).astype(np.uint8))
def round_img(n):
    f = B.font(B.FONT_XB, 50); t = f"ROUND {n}"; tw = f.getlength(t); bw, bh, SS = int(tw + 76), 90, 3
    im = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, bw * SS - 1, bh * SS - 1), radius=bh * SS // 2, fill=B.YELLOW + (255,), outline=(0, 0, 0, 255), width=3 * SS)
    im = im.resize((bw, bh), Image.Resampling.LANCZOS); ImageDraw.Draw(im).text((38, 13), t, font=f, fill=(0, 0, 0, 255)); return im
RB = {}

def split_frame(t, k):
    R = ROUNDS[k]; e = EV["rounds"][k]; rev = e["rev"]; u = t - e["start"]
    z = 1.0 + 0.012 * u
    src = dict(A=R["A"], B=R["B"])
    swapped = "after" in R and t >= rev + 0.55
    if swapped: src = R["after"]
    p = {s: pane(src[s][0], z * src[s][3], src[s][1], src[s][2]) for s in "AB"}
    if t >= rev:
        kk = ease((t - rev) / 0.2); bad = R["bad"]
        p[bad] = hacked(p[bad], kk)
    area = Image.new("RGBA", (W, AREA_H), (255, 255, 255, 255))
    off = {"A": 0, "B": 0}
    if rev <= t < rev + 0.3: off[R["bad"]] = int(14 * math.sin((t - rev) * 80))
    area.paste(p["A"].convert("RGBA"), (off["A"], 0)); area.paste(p["B"].convert("RGBA"), (PW + DIV + off["B"], 0))
    ImageDraw.Draw(area).rectangle((PW, 0, PW + DIV - 1, AREA_H), fill=(255, 255, 255, 255))
    if t >= rev:                                          # 안전한 쪽 초록 테두리
        good = "B" if R["bad"] == "A" else "A"; x0 = 0 if good == "A" else PW + DIV
        al = int(255 * ease((t - rev - 0.2) / 0.2))
        if al > 0:
            ov = Image.new("RGBA", area.size, (0, 0, 0, 0))
            ImageDraw.Draw(ov).rectangle((x0 + 5, 5, x0 + PW - 6, AREA_H - 6), outline=MD.GREEN + (al,), width=12); area.alpha_composite(ov)
    if swapped and t < rev + 0.7: area = B.aflash(area, 1 - (t - rev - 0.55) / 0.15)
    for s, cx in (("A", PW / 2), ("B", PW + DIV + PW / 2)):
        col = (30, 30, 30)
        if t >= rev: col = MD.RED if s == R["bad"] else MD.GREEN
        MD.tag(area, s, cx, 200, col, size=80)
    if t < e["c0"]: MD.tag(area, "VS", W / 2, AREA_H / 2, (20, 20, 20), size=58)
    for j, n in enumerate((3, 2, 1)):
        s0 = e["c0"] + j * COUNT_STEP
        if s0 <= t < s0 + COUNT_STEP: MD.tag(area, str(n), W / 2, AREA_H / 2, MD.RED, size=140, sc=0.6 + 0.4 * pop((t - s0) / 0.25))
    if t >= rev:
        bcx = PW / 2 if R["bad"] == "A" else PW + DIV + PW / 2; gcx = PW + DIV + PW / 2 if R["bad"] == "A" else PW / 2
        MD.tag(area, "HACKED", bcx, AREA_H * 0.52, MD.RED, size=78, rot=-8, sc=0.5 + 0.5 * pop((t - rev) / 0.3))
        MD.tag(area, "SAFE", gcx, AREA_H * 0.52, MD.GREEN, size=78, rot=6, sc=0.5 + 0.5 * pop((t - rev - 0.25) / 0.3))
        if t < rev + 0.12: area = B.aflash(area, 0.7 * (1 - (t - rev) / 0.12))
    if e["start"] + 0.1 <= t < e["c0"]:                   # 라운드 표시
        if k not in RB: RB[k] = round_img(k + 1)
        bi = RB[k]; a = ease((t - e["start"] - 0.1) / 0.25) * (1 - ease((t - (e["c0"] - 0.25)) / 0.2))
        paste_alpha(area, bi, ((W - bi.size[0]) // 2, 30), a)
    return area

LST = []; SHOTS = None
def shots():
    L = lambda i: LST[i]["start"]; r = EV["rounds"]; m3 = (L(11) + r[2]["end"]) / 2
    return [  # (시작, 끝, 그림, z0, z1, cx, cy) — 2초 안팎 컷 + 확대 점프
        (r[0]["split_end"], L(3) - 0.1, "s2b", 1.00, 1.06, 0.55, 0.55),
        (L(3) - 0.1, r[0]["end"], "s2b", 1.65, 1.75, 0.66, 0.66),        # 색이 다른 열쇠 3개
        (r[1]["split_end"], L(7) - 0.1, "s1b", 1.35, 1.45, 0.42, 0.50),   # 방패 자물쇠
        (L(7) - 0.1, r[1]["end"], "s1c", 1.05, 1.12, 0.45, 0.50),         # 연기 손이 방패에 튕김
        (r[2]["split_end"], L(11) - 0.1, "s3b", 1.30, 1.38, 0.40, 0.52),  # 루미가 발바닥으로 '멈춤'
        (L(11) - 0.1, m3, "s3c", 1.00, 1.06, 0.55, 0.52),
        (m3, r[2]["end"], "s3c", 1.45, 1.55, 0.40, 0.48),                 # 주소창 확대
        (EV["E"], EV["total"] + 1, "e1", 1.00, 1.08, 0.55, 0.52),
    ]
def area_at(t):
    for k, e in enumerate(EV["rounds"]):
        if e["start"] <= t < e["split_end"]: return split_frame(t, k)
    sh = next((x for x in SHOTS if x[0] <= t < x[1]), SHOTS[-1])
    a_, b_, n, z0, z1, cx, cy = sh; u = (t - a_) / max(0.1, b_ - a_)
    area = B.view(n, (z0 + (z1 - z0) * ease(u)) * (1 + 0.05 * max(0, 1 - (t - a_) / 0.1)), cx, cy)
    if n == "s3b" and t >= a_ + 2.5:
        MD.tag(area, "NOPE!", 760, 300, MD.RED, size=90, rot=10, sc=0.5 + 0.5 * pop((t - a_ - 2.5) / 0.3))
    return area

# ---------------- 자막 나누기(자막 칸 2줄을 넘으면 둘로) ----------------
def cap_chunks(cap):
    if B.caption_img(cap).size[1] <= 140: return [cap]
    w = cap.split(" "); best = None
    for k in range(1, len(w)):
        a, b = " ".join(w[:k]), " ".join(w[k:])
        if a.count("*") % 2: continue
        if B.caption_img(a).size[1] <= 140 and B.caption_img(b).size[1] <= 140:
            sc = abs(len(a) - len(b))
            if best is None or sc < best[0]: best = (sc, a, b)
    return [best[1], best[2]] if best else [cap]
_CH = {}
def cap_chunk(cap, tt, dur):
    if cap not in _CH: _CH[cap] = cap_chunks(cap)
    ch = _CH[cap]
    if len(ch) == 1: return B.cap_pop(cap, tt, dur)
    n0 = len(ch[0].split(" ")); n = len(cap.split(" ")); d0 = dur * n0 / n
    return B.cap_pop(ch[0], tt, d0) if tt < d0 else B.cap_pop(ch[1], tt - d0, dur - d0)

# ---------------- 메인 ----------------
def main():
    global SHOTS
    B.HOOK_CLIP = os.path.join(P29, "Seedance_클립", "d4_꽁트훅_seedance_clean.mp4")   # 점검 목록용(이번 편은 클립을 쓰지 않음)
    B.preflight()
    ndir = os.path.join(WORK, "narr")
    have = all(os.path.exists(os.path.join(ndir, f"l{i}.wav")) for i in range(len(LINES)))
    if have and not os.environ.get("RETTS"): B.AUDIO_ONLY = True          # 나레이션 캐시가 있으면 다시 만들지 않음(조각마다 같은 소리)
    narr = B.tts_all(); B.AUDIO_ONLY = AUDIO_ONLY
    segs, lines, total = build_timeline(narr)
    nf = int(math.ceil(total * FPS)); total = nf / FPS; EV["total"] = total
    print(f"total {total:.2f}s ({nf} frames)")
    for sg in segs:
        print(f"  {sg['id']}: {sg['start']:.2f}~{sg['end']:.2f}" + "".join(f" | {l['cap']} @{l['start']:.2f}+{l['dur']:.2f}" for l in lines if l["seg"] == sg["id"]))
    LST[:] = lines
    caps = [dict(start=l["start"], dur=l["dur"], cap=l["cap"], seg=l["seg"]) for l in lines]
    for k, e in enumerate(EV["rounds"]):                  # 3·2·1 동안 자막 칸: "A or B?"
        caps.append(dict(start=e["c0"], dur=0.5, cap="*A* or *B?*", seg=f"r{k + 1}"))
    caps.sort(key=lambda c: c["start"])

    if not AUDIO_ONLY or not os.path.exists(RAW):
        SHOTS = shots()
        bars = B.make_bars(); srows = B.summary_rows(); chk = B.check_img()
        bani, bpos, mouth = B.load_bani()
        import lipsync
        mouth_lv = lipsync.levels_from_audio(B.narr_track(narr, lines, total), 24000, FPS, nf + 1, lines)
        nb = len(bani["b1"]["frames"]); per = 2 * nb - 2
        def bani_at(fi):
            lv = int(mouth_lv[min(len(mouth_lv) - 1, fi)])
            i = fi % per; i = i if i < nb else per - i
            c = bani["b1"]; arr = c["frames"][i]; nose = c["nose"][i]
            if nose is not None: arr = arr.copy(); mouth.paste(arr, nose, lv, 1.0)
            im = Image.fromarray(arr, "RGBA")
            return im.resize((im.width // B.BANI_SS, im.height // B.BANI_SS), Image.Resampling.LANCZOS)
        SUM0 = lines[12]["start"]

        def render(fi):
            t = fi / FPS
            si = next((i for i, s_ in enumerate(segs) if s_["start"] <= t < s_["end"]), len(segs) - 1)
            seg = segs[si]
            arr = np.asarray(area_at(t).convert("RGB")); hw = B.WHIP / 2
            nxt = segs[si + 1] if si + 1 < len(segs) else None
            if nxt and nxt["trans"] == "whip" and t > seg["end"] - hw: arr = whip(arr, (t - (seg["end"] - hw)) / hw, -1)
            if seg["trans"] == "whip" and t < seg["start"] + hw: arr = whip(arr, (t - seg["start"]) / hw, +1)
            area = Image.fromarray(arr).convert("RGBA")
            for l in lines:
                if l["i"] in ICONS:
                    k, lead = ICONS[l["i"]]; area = FX.popup(area, k, t - (l["start"] + lead))
            if t >= SUM0:                                                   # 끝: 요약 3줄 + 체크
                for i, row in enumerate(srows):
                    b0 = SUM0 + 0.15 + i * 0.35; on = ease((t - b0) / 0.3)
                    if on <= 0: continue
                    y = 40 + i * 100; rx = 36
                    paste_alpha(area, row, (rx + (1 - on) * 40, y), on)
                    ck = ease((t - b0 - 0.3) / 0.25)
                    if ck > 0:
                        s_ = 0.6 + 0.4 * min(1, ck * 1.15)
                        cs = chk.resize((max(2, int(52 * s_)),) * 2, Image.Resampling.LANCZOS)
                        paste_alpha(area, cs, (rx + row.size[0] + 40 - cs.size[0] / 2, y + 41 - cs.size[1] / 2), ck)
                ts = lines[13]["start"]
                if t >= ts: MD.tag(area, "? / 3", 300, 720, B.YELLOW, size=110, rot=-6, sc=0.5 + 0.5 * pop((t - ts) / 0.3))
            frame = bars.copy(); frame.paste(area.convert("RGB"), (0, TOP))
            for j, c in enumerate(caps):
                st = c["start"] - 0.08
                en = caps[j + 1]["start"] - 0.08 if j + 1 < len(caps) else total - 2 / FPS
                en = min(en, c["start"] + c["dur"] + 1.6)
                if j + 1 == len(caps): en = total - 2 / FPS
                if st <= t < en:
                    a = (ease((t - st) / 0.12) if st > 0 else 1) * (1 - ease((t - (en - 0.12)) / 0.12))
                    ci = cap_chunk(c["cap"], t - c["start"], c["dur"])
                    paste_alpha(frame, ci, (CAP_X, SUB_TOP + (SUB_BOT - SUB_TOP - ci.size[1]) / 2 + 4), a)
            frame.alpha_composite(bani_at(fi), bpos)
            return frame.convert("RGB")

        if PREVIEW:
            pdir = os.path.join(HERE, "preview"); os.makedirs(pdir, exist_ok=True)
            for ts in sorted(float(x) for x in PREVIEW.split(",")):
                render(min(nf - 1, int(round(ts * FPS)))).save(os.path.join(pdir, f"t{ts:05.2f}.png"))
            print("preview saved"); return
        CH = os.environ.get("CHUNK")
        enc = lambda p: ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-b:v", "10M", "-maxrate", "14M",
                         "-bufsize", "20M", "-pix_fmt", "yuv420p", "-profile:v", "high", p]
        fa, fb = (int(x) for x in CH.split(",")) if CH else (0, nf); fb = min(fb, nf)
        part = os.path.join(WORK, f"part_{fa:05d}.mp4") if CH else RAW
        ff = subprocess.Popen(enc(part), stdin=subprocess.PIPE)
        for fi in range(fa, fb): ff.stdin.write(render(fi).tobytes())
        ff.stdin.close(); ff.wait(); print("part", fa, fb, "of", nf); return

    # ---------------- 오디오 ----------------
    import soundfile as sf
    sr = 24000
    track = np.zeros(int(round(total * sr)), np.float32); speech = []
    for l in lines:
        s, _ = narr[l["i"]]; i0 = int(l["start"] * sr); s = s[:len(track) - i0]; track[i0:i0 + len(s)] += s; speech.append(s)
    pk = np.max(np.abs(track)); track *= 0.89 / pk
    def addfx(t0, x, g):
        i0 = int(t0 * sr); x = (x * g)[:max(0, len(track) - i0)]; track[i0:i0 + len(x)] += x
    fx = []
    for k, e in enumerate(EV["rounds"]):
        if k: fx.append((e["start"], MD.sfx("whoosh"), 0.5))
        fx += [(e["c0"] + j * COUNT_STEP, MD.sfx("tick"), 0.9) for j in range(3)]
        fx += [(e["rev"], MD.sfx("buzz"), 0.6), (e["rev"] + 0.25, MD.sfx("ding"), 0.45)]
        if "after" in ROUNDS[k]: fx.append((e["rev"] + 0.55, MD.sfx("pop"), 0.5))
    fx.append((EV["E"], MD.sfx("whoosh"), 0.5))
    fx += [(lines[12]["start"] + 0.45 + i * 0.35, MD.sfx("tick"), 0.6) for i in range(3)]
    fx.append((lines[13]["start"], MD.sfx("pop"), 0.5))
    for t0, x, g in fx: addfx(t0, x, g)
    for l in lines:
        if l["i"] in ICONS:
            k, lead = ICONS[l["i"]]; addfx(l["start"] + lead, FX.sfx(sr, k), ICON_SFX_GAIN)
    track = np.clip(track, -0.97, 0.97); sf.write(NARR_WAV, track, sr)
    sp = np.concatenate(speech) * (0.89 / pk)
    ndb = 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    bgm = (sorted(glob.glob(os.path.join(HERE, "*bgm.mp3"))) or [None])[0]
    if not bgm: raise FileNotFoundError("편 폴더에 *_bgm.mp3 없음")
    pr = os.path.join(WORK, "bgm_full.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bgm, "-ac", "2", "-ar", "48000", pr], check=True)
    m, _ = sf.read(pr, dtype="float32"); n48 = int(round(total * 48000))
    if len(m) < n48: m = np.concatenate([m] * (n48 // len(m) + 1))
    lb = m[:n48]
    gain = (ndb - BGM_BELOW_DB) - 20 * math.log10(np.sqrt(np.mean(lb ** 2)) + 1e-9)
    env = np.ones(n48, np.float32); fi_, fo = int(0.4 * 48000), int(1.5 * 48000)
    env[:fi_] = np.linspace(0, 1, fi_); env[n48 - fo:] = (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, fo)))
    from scipy.signal import resample_poly
    nar = resample_poly(track, 2, 1).astype(np.float32); nar = np.pad(nar, (0, max(0, n48 - len(nar))))[:n48]
    mixd = nar[:, None] + lb * (10 ** (gain / 20)) * env[:, None]
    pk2 = np.max(np.abs(mixd))
    if pk2 > 0.98: mixd *= 0.98 / pk2
    MIXW = os.path.join(WORK, "mix.wav"); sf.write(MIXW, mixd.astype(np.float32), 48000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", RAW, "-i", MIXW, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print(f"BGM {os.path.basename(bgm)} gain {gain:+.1f} dB")
    json.dump({"events": EV, "total": total, "scenes": segs,
               "lines": [{k: l[k] for k in ("seg", "start", "dur", "cap")} for l in lines]},
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    print("done", OUT)

if __name__ == "__main__":
    main()

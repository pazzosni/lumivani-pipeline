# -*- coding: utf-8 -*-
"""
build_1125.py — LUMIVANI 숏폼 1125-01 「루프: 쇼핑 계정 3가지」 조립 스크립트
(1112-01과 같은 정보 3가지, 이번 주 컨셉 비교 2편째 — 연출 기법: 반복 재생(루프))

루프 규칙(2026-11-25 사용자 결정 — 2차 수정본):
  ① 루프라고 티 내지 않음("and..." 같은 끊긴 말 금지)
  ② 첫 장면 = 해결된 장면(s1c: 연기 손이 방패에 막힘, 루미 엄지척) — "That's how Lumi stopped someone shopping with his account."
  ③ 중간 = 그렇게 막을 수 있었던 이유 3가지(STEP 1·2·3)
  ④ 끝 = 같은 해결된 장면 위에 요약 3줄이 하나씩 뜨며 "Own passwords, two-step login, and typing the address," → 첫 문장으로 이어짐
  ⑤ 끝 장면의 카메라(천천히 다가감)가 같은 속도로 첫 장면에 이어지고, 요약 3줄은 처음 1.6초까지 떠 있다가 내려감
  ⑥ BGM 끝부분을 '처음 부분 바로 앞 음악'으로 바꿔 끼움, 페이드 없음 / 공유 유도는 영상에 넣지 않음(설명란·고정 댓글)
그림: 22번 편(1112-01) 그림 재사용(반짝이 표시는 wm_clean으로 지움) / 공용 함수는 29번 편 build_1124.py·make_demos.py
사용법 (편 폴더): PREVIEW="0,4.9,30.0" python3 build_1125.py / CHUNK="0,200" python3 build_1125.py → 조각 이어 붙인 뒤 python3 build_1125.py audio
"""
import os, sys, glob, math, json, subprocess
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)
P29 = os.path.join(UP, "29. 1124-01 바니 잔소리 쇼핑 계정 3가지")
sys.path.insert(0, P29); sys.path.insert(0, UP)
import build_1124 as B                                   # 화면 배치·자막·바니 립싱크·배지·요약 그대로 씀
import make_demos as MD
sys.path.insert(0, HERE); import icon_fx_1125 as FX
from build_1124 import ease, pop, paste_alpha, whip, W, H, FPS, TOP, AREA_H, SUB_TOP, SUB_BOT, CAP_X

EP = "1125-01"
AUDIO_ONLY = B.AUDIO_ONLY; PREVIEW = B.PREVIEW
FINAL_DIR = os.path.join(HERE, "final"); os.makedirs(FINAL_DIR, exist_ok=True)
OUT = os.path.join(FINAL_DIR, f"{EP}_final.mp4")
WORK = os.path.join(HERE, "_build"); os.makedirs(WORK, exist_ok=True)
RAW = os.path.join(WORK, "video_noaudio.mp4"); NARR_WAV = os.path.join(WORK, "narration.wav")
B.WORK = WORK                                             # 나레이션·코 위치 캐시를 이 편 폴더에

B.TITLE = [("HOW TO STOP", False), ("ACCOUNT THIEVES", True)]
B.SUMMARY = ["A password per store", "Two-step login", "Type the address yourself"]
# 루프 설계(2026-11-25 사용자 지시 2차): '루프'라고 티 내지 않음
#  첫 장면 = 해결된 장면(s1c: 연기 손이 방패에 막히고 루미 엄지척) + 요약 3줄이 이미 떠 있음 → 말하는 동안 요약이 내려감
#  중간 = 그렇게 막을 수 있었던 이유 3가지 / 끝 = 같은 해결된 장면 위에 요약 3줄이 하나씩 뜨며 3가지를 말함
#  끝 문장 "Own passwords, two-step login, and typing the address," → 첫 문장 "That's how Lumi stopped ..."
#  끝 장면 확대가 같은 속도로 그대로 첫 장면으로 이어짐(같은 그림의 같은 카메라 움직임)
LINES = [
    ("hook", 0.08, "That's how Lumi stopped someone shopping with *his account.*"),
    ("hook", 0,    "*Three things* made it work."),
    ("s1",   0,    "One. A *different password* for every store."),
    ("s1",   0,    "One leak won't open *them all.*"),
    ("s1",   0,    "A *password manager* remembers them for him."),
    ("s2",   0,    "Two. *Two-step login.*"),
    ("s2",   0,    "It asks for a *code* sent to him."),
    ("s2",   0,    "So a password alone is *not enough.*"),
    ("s2",   0,    "The thief had his password, but *got stuck.*"),
    ("s3",   0,    "Three. He *didn't tap* the deal link."),
    ("s3",   0,    "Fake deals pile up during *big sales.*"),
    ("s3",   0,    "He *typed* the store's address himself."),
    ("end",  0,    "Own passwords, two-step login, and typing the address,"),
]
B.LINES = LINES
GAP = 0.30
BGM_BELOW_DB = 12.0          # 2번 a-very-happy-christmas (기본 12)
# BGM 루프(2026-11-25 3차 — "뚝 끊기는 음악으로 루프 지점이 티 난다" 지적 해결)
#  ① 이 곡은 박자 64개(16마디, 약 34.0초)마다 거의 똑같이 반복됨(librosa 분석: 화음 유사도 0.99) → 그 한 바퀴를 통째로 씀
#     = 끝난 지점의 음악이 처음 음악과 그대로 이어짐(다른 부분을 섞지 않음)
#  ② 영상 길이 = 832프레임(34.6667초) = 48kHz에서 1024샘플 AAC 조각 정확히 1625개 → 압축 때 끝에 무음이 덧붙지 않음
#  ③ 음악 한 바퀴(33.99초)를 영상 길이에 맞게 약 2% 느리게(음 높이 그대로) 늘림 — 112 → 110 BPM
#  ④ 이음새는 거의 같은 음악끼리 0.08초만 겹쳐 잡음(딸깍) 방지. 페이드 없음
NF = 832; TARGET = NF / 24
BGM_A0, BGM_A1 = 29.768, 63.762    # 반복 한 바퀴 시작·끝(박자 위치, 초) — 영상 0초 = 곡 29.768초
XF = 0.08
BGM_FADE = 5.0              # BGM 처음·끝 페이드(초) — 사용자 지시
LOOP_PIC = "s1c"; LOOP_Z = 1.06; LOOP_V = 0.012; LOOP_CX, LOOP_CY = 0.5, 0.5   # 이음새 지점 확대 1.06, 초당 0.012씩 다가감
ICONS = {2: ("keys", 0.30), 6: ("code", 0.25), 11: ("address", 0.05)}   # 대사 번호: (연출, 대사 시작 뒤 몇 초에)
ICON_SFX_GAIN = 0.55
ROWS_OUT = 1.6               # 처음에 떠 있던 요약 3줄이 내려가는 시각

# ---------------- 타임라인 ----------------
EV = {}
def build_timeline(narr, p=0.0):
    """p: 모든 대사 사이 간격에 더하는 초 — 영상 길이를 BGM 반복 주기(TARGET)에 정확히 맞추려고 씀"""
    d = lambda i: len(narr[i][0]) / narr[i][1]; G = GAP + p
    st = {0: LINES[0][1]}
    st[1] = st[0] + d(0) + 0.35 + p
    S1 = st[1] + d(1) + 0.35 + p
    st[2] = S1 + 0.25; st[3] = st[2] + d(2) + G; st[4] = st[3] + d(3) + G
    S2 = st[4] + d(4) + 0.4 + p
    st[5] = S2 + 0.25; st[6] = st[5] + d(5) + G; st[7] = st[6] + d(6) + G; st[8] = st[7] + d(7) + G
    S3 = st[8] + d(8) + 0.4 + p
    st[9] = S3 + 0.25; st[10] = st[9] + d(9) + G; st[11] = st[10] + d(10) + G
    E = st[11] + d(11) + 0.4 + p
    st[12] = E + 0.3 + p
    total = st[12] + d(12) + 0.12                       # 끝 문장 쉼표 뒤 짧게 → 바로 첫 문장
    EV.update(S1=S1, S2=S2, S3=S3, E=E, total=total)
    bounds = [("hook", 0, S1, None), ("s1", S1, S2, 1), ("s2", S2, S3, 2), ("s3", S3, E, 3), ("end", E, total, None)]
    tl = [dict(sc=dict(id=k, badge=bd, trans=("whip" if k in ("s2", "s3") else "cut")), start=a_, end=b_, lines=[]) for k, a_, b_, bd in bounds]
    lines = []
    for i, (sid, _, cap) in enumerate(LINES):
        L = dict(i=i, seg=sid, start=st[i], dur=d(i), cap=cap); lines.append(L)
        next(g for g in tl if g["sc"]["id"] == sid)["lines"].append(L)
    return tl, lines, total

# ---------------- 그림 칸 ----------------
LST = []
SHOTS = None
def shots():
    e = EV; L = lambda i: LST[i]["start"]
    m3 = (L(11) + e["E"]) / 2
    return [  # (시작, 끝, 그림, z0, z1, cx, cy) — 2초 안팎 컷 + 확대 점프
        (e["S1"], L(3) - 0.1, "s2b", 1.00, 1.06, 0.55, 0.55),
        (L(3) - 0.1, L(4) - 0.1, "s2c", 1.00, 1.06, 0.40, 0.52),   # 빨간 문만 뚫리고 나머지는 잠김
        (L(4) - 0.1, e["S2"], "s2b", 1.65, 1.75, 0.66, 0.66),      # 열쇠 묶음 확대
        (e["S2"], L(6) - 0.1, "s1a", 1.00, 1.06, 0.50, 0.50),
        (L(6) - 0.1, L(7) - 0.1, "s1b", 1.35, 1.45, 0.42, 0.50),   # 방패 자물쇠 확대
        (L(7) - 0.1, L(8) - 0.1, "s1b", 1.00, 1.06, 0.55, 0.50),
        (L(8) - 0.1, e["S3"], "s1c", 1.05, 1.12, 0.45, 0.50),      # 도둑이 방패에 막힘
        (e["S3"], L(10) - 0.1, "s3a", 1.00, 1.10, 0.45, 0.50),
        (L(10) - 0.1, L(11) - 0.1, "s3b", 1.30, 1.38, 0.40, 0.52),  # 낚싯바늘 봉투 확대
        (L(11) - 0.1, m3, "s3c", 1.00, 1.06, 0.55, 0.52),
        (m3, e["E"], "s3c", 1.45, 1.55, 0.40, 0.48),               # 장바구니 화면 확대
    ]
def sh_frame(t, sh):
    a_, b_, n, z0, z1, cx, cy = sh; u = (t - a_) / max(0.1, b_ - a_)
    return B.view(n, (z0 + (z1 - z0) * ease(u)) * (1 + 0.05 * max(0, 1 - (t - a_) / 0.1)), cx, cy)

def loop_z(t):                                             # 해결된 장면의 카메라: 끝 → 처음이 한 줄기 움직임
    T = EV["total"]
    return LOOP_Z + LOOP_V * (t if t < EV["S1"] else t - T)
def area_at(t):
    e = EV
    if t < e["S1"] or t >= e["E"]:
        return B.view(LOOP_PIC, loop_z(t), LOOP_CX, LOOP_CY)
    sh = next((x for x in SHOTS if x[0] <= t < x[1]), SHOTS[-1])
    area = sh_frame(t, sh)
    if sh[2] == "s2c" and t >= sh[0] + 0.25:              # 뚫린 문 하나 / 잠긴 문 둘
        u = t - sh[0] - 0.25
        MD.tag(area, "1 OPEN", 250, 230, MD.RED, size=54, sc=0.5 + 0.5 * pop(u / 0.3))
        if u > 0.35: MD.tag(area, "LOCKED", 760, 230, (30, 150, 90), size=54, sc=0.5 + 0.5 * pop((u - 0.35) / 0.3))
    if sh[2] == "s3b" and t >= sh[0] + 0.3:                 # 루미가 발로 밀어냄
        MD.tag(area, "NOPE!", 760, 300, MD.RED, size=90, rot=10, sc=0.5 + 0.5 * pop((t - sh[0] - 0.3) / 0.3))
    if sh[2] == "s3a" and t >= e["S3"] + 0.3:
        MD.tag(area, "BAIT", 330, 260, MD.RED, size=80, rot=-8, sc=0.5 + 0.5 * pop((t - e["S3"] - 0.3) / 0.3))
    return area


# ---------------- 자막 나누기 ----------------
def cap_chunks(cap):
    """자막 칸(2줄)을 넘는 대사는 단어 경계에서 나눠 차례로 보여 줌 — 화면(그림 칸)을 덮지 않게(2026-11-25 지적)"""
    if B.caption_img(cap).size[1] <= 140: return [cap]
    w = cap.split(" "); best = None
    for k in range(1, len(w)):
        a, b = " ".join(w[:k]), " ".join(w[k:])
        if a.count("*") % 2: continue                              # 강조(*…*) 중간에서 자르지 않음
        if B.caption_img(a).size[1] <= 140 and B.caption_img(b).size[1] <= 140:
            sc = abs(len(a) - len(b))
            if best is None or sc < best[0]: best = (sc, a, b)
    return [best[1], best[2]] if best else [cap]
_CH = {}
def cap_chunk(cap, tt, dur):
    if cap not in _CH: _CH[cap] = cap_chunks(cap)
    ch = _CH[cap]
    if len(ch) == 1: return B.cap_pop(cap, tt, dur)
    n0 = len(ch[0].split(" ")); n = len(cap.split(" ")); d0 = dur * n0 / n    # 말하는 단어 수 비율로 시간 나눔
    return B.cap_pop(ch[0], tt, d0) if tt < d0 else B.cap_pop(ch[1], tt - d0, dur - d0)

# ---------------- BGM 루프 ----------------
def loop_bgm(bgm, total, sr=48000):
    import soundfile as sf
    pr = os.path.join(WORK, "bgm_full.wav")
    if not os.path.exists(pr):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bgm, "-ac", "2", "-ar", str(sr), pr], check=True)
    m, _ = sf.read(pr, dtype="float32")
    # 한 바퀴 길이를 박자 단위로 다듬기: 처음 3초와 '한 바퀴 뒤 3초'의 소리 모양(엔벨로프)이 가장 잘 겹치는 지점 찾기(±40ms)
    mono = m.mean(1); env = np.abs(mono); k = int(0.005 * sr)
    env = np.convolve(env, np.ones(k) / k, "same")
    a0 = int(BGM_A0 * sr); L0 = int((BGM_A1 - BGM_A0) * sr); w = int(3 * sr); best = None
    for dd in range(-int(0.04 * sr), int(0.04 * sr) + 1, int(0.0005 * sr)):
        c = np.corrcoef(env[a0:a0 + w], env[a0 + L0 + dd:a0 + L0 + dd + w])[0, 1]
        if best is None or c > best[0]: best = (c, dd)
    L = L0 + best[1]
    print(f"BGM 한 바퀴 {L / sr:.4f}s (박자 위치 보정 {best[1] / sr * 1000:+.1f}ms, 겹침 {best[0]:.3f})")
    x = int(XF * sr)
    seg = m[a0:a0 + L].copy()
    w_ = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, x)))[:, None].astype(np.float32)
    seg[L - x:] = seg[L - x:] * np.sqrt(1 - w_) + m[a0 - x:a0] * np.sqrt(w_)    # 끝 0.08초: '시작 바로 앞' 음악으로(사실상 같은 음악)
    raw = os.path.join(WORK, "bgm_cycle.wav"); sf.write(raw, seg, sr)
    rate = (L / sr) / total                                      # 1보다 작으면 느리게
    p = os.path.join(WORK, "bgm_loop.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"atempo={rate:.6f}", "-ar", str(sr), p], check=True)
    out, _ = sf.read(p, dtype="float32"); n = int(round(total * sr))
    if len(out) < n: out = np.concatenate([out, out[:n - len(out)]])   # 모자란 몇 샘플은 처음 소리로(무음 아님)
    out = out[:n]; sf.write(p, out, sr)
    print(f"BGM 속도 {rate:.4f}배, {n}샘플")
    return p, out

# ---------------- 메인 ----------------
def main():
    global SHOTS
    B.HOOK_CLIP = os.path.join(P29, "Seedance_클립", "d5_변신훅_seedance_clean.mp4")   # 점검 목록용(이번 편은 클립을 쓰지 않음)
    B.preflight()
    narr = B.tts_all()
    t0 = build_timeline(narr, 0.0)[2]; t1 = build_timeline(narr, 1.0)[2]
    pad = (TARGET - t0) / (t1 - t0)                          # 간격을 조금씩 늘려 정확히 TARGET 길이로
    tl, lines, total = build_timeline(narr, pad)
    print(f"간격 추가 {pad:+.3f}s (자연 길이 {t0:.2f}s → {total:.3f}s)")
    SUM_START = EV["E"] + 0.3
    print(f"total {total:.2f}s")
    for seg in tl:
        print(f"  {seg['sc']['id']}: {seg['start']:.2f}~{seg['end']:.2f}" +
              "".join(f" | {l['cap']} @{l['start']:.2f}+{l['dur']:.2f}" for l in seg["lines"]))
    nf = NF; total = nf / FPS; EV["total"] = total          # 832프레임 = 34.6667초 = AAC 1625조각(끝에 무음 채움이 생기지 않는 길이)
    LST_ = lines

    if not AUDIO_ONLY or not os.path.exists(RAW):
        LST[:] = lines; SHOTS = shots()
        bars = B.make_bars(); badges = {n: B.badge_img(n) for n in (1, 2, 3)}
        srows = B.summary_rows(); chk = B.check_img()
        bani, bpos, mouth = B.load_bani()
        import lipsync
        mouth_lv = lipsync.levels_from_audio(B.narr_track(narr, lines, total), 24000, FPS, nf + 1, lines)
        nb = len(bani["b1"]["frames"]); per = 2 * nb - 2
        cyc = max(1, round(nf / per)); rate = cyc * per / nf               # 숨쉬기 동작을 정수 바퀴로 → 끝 프레임 = 첫 프레임
        def b_idx(fi):
            i = int(round(fi * rate)) % per
            return i if i < nb else per - i
        def bani_at(fi):
            lv = int(mouth_lv[min(len(mouth_lv) - 1, fi)]) if fi < nf else 0
            c = bani["b1"]; i = b_idx(fi); arr = c["frames"][i]; nose = c["nose"][i]
            if nose is not None: arr = arr.copy(); mouth.paste(arr, nose, lv, 1.0)
            im = Image.fromarray(arr, "RGBA")
            return im.resize((im.width // B.BANI_SS, im.height // B.BANI_SS), Image.Resampling.LANCZOS)

        def render(fi):
            t = fi / FPS
            si = next((i for i, s_ in enumerate(tl) if s_["start"] <= t < s_["end"]), len(tl) - 1)
            seg = tl[si]; sc = seg["sc"]
            arr = np.asarray(area_at(t).convert("RGB")); hw = B.WHIP / 2
            nxt = tl[si + 1] if si + 1 < len(tl) else None
            if nxt and nxt["sc"]["trans"] == "whip" and t > seg["end"] - hw: arr = whip(arr, (t - (seg["end"] - hw)) / hw, -1)
            if sc["trans"] == "whip" and t < seg["start"] + hw: arr = whip(arr, (t - seg["start"]) / hw, +1)
            area = Image.fromarray(arr).convert("RGBA")
            for l in lines:                                              # 아이콘 연출(STEP마다 다름)
                if l["i"] in ICONS:
                    k, lead = ICONS[l["i"]]; area = FX.popup(area, k, t - (l["start"] + lead))
            if sc["badge"]:
                a = ease((t - (seg["start"] + 0.15)) / 0.25) * (1 - ease((t - (seg["end"] - 0.3)) / 0.2))
                bi = badges[sc["badge"]]; paste_alpha(area, bi, ((W - bi.size[0]) // 2, 30), a)
            def rows(on_k, ck_k):                                        # 요약 3줄(체크 포함)
                for i, row in enumerate(srows):
                    on = on_k(i)
                    if on <= 0: continue
                    y = 40 + i * 100; rx = 36
                    paste_alpha(area, row, (rx + (1 - on) * 40, y), on)
                    ck = ck_k(i)
                    if ck > 0:
                        s_ = 0.6 + 0.4 * min(1, ck * 1.15) + 0.08 * math.sin(min(1, ck) * math.pi)
                        cs = chk.resize((max(2, int(52 * s_)),) * 2, Image.Resampling.LANCZOS)
                        paste_alpha(area, cs, (rx + row.size[0] + 40 - cs.size[0] / 2, y + 41 - cs.size[1] / 2), ck)
            if t >= SUM_START - 0.1:                                     # 끝: 3가지를 말하는 박자에 맞춰 하나씩
                beat = [SUM_START + k * LST[12]["dur"] * 0.32 for k in range(3)]
                rows(lambda i: ease((t - beat[i]) / 0.3), lambda i: ease((t - beat[i] - 0.3) / 0.25))
            elif t < ROWS_OUT + 0.6:                                     # 처음: 끝에서 떠 있던 요약이 그대로 이어지다 내려감
                rows(lambda i: 1 - ease((t - (ROWS_OUT + (2 - i) * 0.12)) / 0.25), lambda i: 1.0)
            frame = bars.copy(); frame.paste(area.convert("RGB"), (0, TOP))
            for j, l in enumerate(lines):                             # 자막(단어 팝) — 마지막 대사는 끝 프레임 전에 내림
                st = l["start"] - 0.08
                en = lines[j + 1]["start"] - 0.08 if j + 1 < len(lines) else total - 2 / FPS
                en = min(en, l["start"] + l["dur"] + 1.6)
                en = min(en, next(g["end"] for g in tl if g["sc"]["id"] == l["seg"]))
                if j + 1 == len(lines): en = total - 2 / FPS
                if st <= t < en:
                    a = (ease((t - st) / 0.12) if st > 0 else 1) * (1 - ease((t - (en - 0.12)) / 0.12))
                    ci = cap_chunk(l["cap"], t - l["start"], l["dur"])
                    paste_alpha(frame, ci, (CAP_X, SUB_TOP + (SUB_BOT - SUB_TOP - ci.size[1]) / 2 + 4), a)
            frame.alpha_composite(bani_at(fi), bpos)
            return frame.convert("RGB")

        if PREVIEW:
            pdir = os.path.join(HERE, "preview"); os.makedirs(pdir, exist_ok=True)
            for ts in sorted(float(x) for x in PREVIEW.split(",")):
                fi = min(nf, int(round(ts * FPS)))
                render(fi).save(os.path.join(pdir, f"t{ts:05.2f}.png"))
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
    e = EV
    for t0, x, g in [(e["S1"], MD.sfx("whoosh"), 0.5), (LST_[3]["start"] + 0.15, MD.sfx("pop"), 0.5), (LST_[3]["start"] + 0.5, MD.sfx("ding"), 0.35),
                     (e["S3"] + 0.3, MD.sfx("pop"), 0.6), (LST_[10]["start"] - 0.1 + 0.3, MD.sfx("buzz"), 0.5)] + [
                     (SUM_START + k * LST_[12]["dur"] * 0.32 + 0.3, MD.sfx("tick"), 0.6) for k in range(3)]:
        addfx(t0, x, g)
    for l in lines:
        if l["i"] in ICONS:
            k, lead = ICONS[l["i"]]; addfx(l["start"] + lead, FX.sfx(sr, k), ICON_SFX_GAIN)
    track = np.clip(track, -0.97, 0.97); sf.write(NARR_WAV, track, sr)
    sp = np.concatenate(speech) * (0.89 / pk)
    ndb = 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    bgm = (sorted(glob.glob(os.path.join(HERE, "*bgm.mp3"))) or [None])[0]
    if not bgm: raise FileNotFoundError("편 폴더에 *_bgm.mp3 없음")
    lp, lb = loop_bgm(bgm, total)
    gain = (ndb - BGM_BELOW_DB) - 20 * math.log10(np.sqrt(np.mean(lb ** 2)) + 1e-9)
    from scipy.signal import resample_poly
    n48 = int(round(total * 48000))
    nar = resample_poly(track, 2, 1).astype(np.float32)
    nar = np.pad(nar, (0, max(0, n48 - len(nar))))[:n48]
    # 2026-11-25 사용자 지시(프리뷰로 들어 보니 이음새가 여전히 툭 끊김): BGM만 처음 5초 서서히 커지고 마지막 5초 서서히 무음 → 이음새는 BGM이 없는 구간
    fd = int(BGM_FADE * 48000); env = np.ones(n48, np.float32)
    ramp = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fd))).astype(np.float32)
    env[:fd] = ramp; env[n48 - fd:] = ramp[::-1]
    mixd = nar[:, None] + lb * (10 ** (gain / 20)) * env[:, None]
    pk2 = np.max(np.abs(mixd))
    if pk2 > 0.98: mixd *= 0.98 / pk2
    MIXW = os.path.join(WORK, "mix_loop.wav"); sf.write(MIXW, mixd.astype(np.float32), 48000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", RAW, "-i", MIXW, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
    print(f"BGM {os.path.basename(bgm)} gain {gain:+.1f} dB (반복 한 바퀴 통째, {total:.4f}s)")
    json.dump({"events": EV, "total": total, "scenes": [{"id": s["sc"]["id"], "start": s["start"], "end": s["end"]} for s in tl],
               "lines": [{k: l[k] for k in ("seg", "start", "dur", "cap")} for l in lines]},
              open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    print("done", OUT)

if __name__ == "__main__":
    main()

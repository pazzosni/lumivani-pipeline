# -*- coding: utf-8 -*-
"""word_times.py — 나레이션 단어별 시작 시각 뽑기 (2026-12-04, 자막 단어 등장을 나레이션과 맞추기)
build_drama.py가 자막 단어를 '실제로 그 단어를 말하기 시작하는 순간'에 띄우도록 _build/word_times.json을 만든다.
  - 나레이션 wav(_build/narr/편번호_키.wav)를 build_drama.py의 say()와 똑같이 앞뒤를 잘라서 쓰므로 시각이 그대로 맞음
  - 음성 인식: faster-whisper(small.en, CPU) — 처음 한 번 모델을 내려받음(약 250MB)
  - 단어 수가 ep.py 자막과 다르면 build_drama.py가 그 대사만 예전 방식(고르게)으로 띄움 → 실행 끝에 '단어 수 다름' 목록을 보여 줌
준비(한 번): python -m pip install faster-whisper soundfile scipy
사용(편 폴더에서, 나레이션 wav가 생긴 뒤 = build_drama.py를 PREVIEW로 한 번 돌린 뒤):  python ../word_times.py
"""
import os, sys, glob, json, importlib.util
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

EPD = os.getcwd(); WORK = os.path.join(EPD, "_build"); NDIR = os.path.join(WORK, "narr")
spec = importlib.util.spec_from_file_location("ep", os.path.join(EPD, "ep.py")); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)

def trimmed(p):
    """make_demos.say()와 같은 자르기"""
    s, sr = sf.read(p, dtype="float32"); idx = np.where(np.abs(s) > 0.01)[0]
    return s[max(0, idx[0] - 600): idx[-1] + 1500], sr

def refine(s, sr, ws):
    """Whisper 시작 시각 보정: 쉼(0.1초 이상 조용) 뒤 단어를 Whisper가 앞 단어 끝에 붙여 버리는 경우가 있어
    ① 쉼에 걸친 단어(쉼 끝 전에 시작해 쉼 뒤까지 이어짐)는 쉼 끝으로 ② 시작 지점이 조용하면(파열음 앞 막힘 등) 0.25초 안의 첫 소리로 옮김"""
    hop = int(sr * 0.01); env = np.array([np.sqrt(np.mean(s[i:i + hop] ** 2)) for i in range(0, len(s) - hop, hop)])
    db = 20 * np.log10(env + 1e-9); loud = db > db.max() - 30; n = len(db)
    pauses, i = [], 0
    while i < n:
        if not loud[i]:
            j = i
            while j < n and not loud[j]: j += 1
            if j - i >= 10 and i > 0 and j < n: pauses.append((i * 0.01, j * 0.01))
            i = j
        else: i += 1
    out = []
    for w, t0, t1 in ws:
        r = t0
        for ps, pe in pauses:
            if r < pe and t1 > pe + 0.03 and r >= ps - 0.15: r = pe
        k = int(r / 0.01)
        if k < n and not loud[k]:
            for j in range(k, min(n, k + 25)):
                if loud[j]: r = j * 0.01; break
        out.append([w, round(max(r, t0), 3), t1, t0])
    return out

def nwords(text):
    return len([w for w in text.replace("*", "").split(" ") if w])

def main():
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    out, bad = {}, []
    for k, text in C.LINES.items():
        p = os.path.join(NDIR, f"{C.EP}_{k}.wav")
        if not os.path.exists(p): bad.append((k, "wav 없음")); continue
        s, sr = trimmed(p); a = resample_poly(s, 16000, sr).astype(np.float32)
        segs, _ = m.transcribe(a, word_timestamps=True, language="en", beam_size=5)
        ws = [[w.word.strip(), round(float(w.start), 3), round(float(w.end), 3)] for sg in segs for w in sg.words]
        ws = refine(s, sr, ws)                                  # [단어, 보정한 시작, 끝, Whisper 원래 시작]
        out[k] = dict(len=round(len(s) / sr, 3), text=text, words=ws)
        if len(ws) != nwords(text): bad.append((k, f"단어 수 다름 {len(ws)} vs {nwords(text)}"))
        print(k, " ".join(f"{w}@{t0:.2f}" + (f"(←{r0:.2f})" if abs(t0 - r0) > 0.02 else "") for w, t0, _, r0 in ws))
    json.dump(out, open(os.path.join(WORK, "word_times.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("저장:", os.path.join(WORK, "word_times.json"))
    for k, why in bad: print("  주의", k, why, "→ 이 대사는 예전처럼 고르게 띄움")

if __name__ == "__main__":
    main()

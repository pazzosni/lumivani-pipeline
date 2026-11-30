# -*- coding: utf-8 -*-
r"""
bgm_swap.py — 이미 만든 LUMIVANI 숏폼들의 배경음악만 새 곡으로 바꾸는 스크립트 (2026-10-12)

새 BGM: Mixkit 「Driving Ambition」 (mixkit-driving-ambition-32_bgm.mp3, Mixkit Free License)
  - 영상(그림)과 나레이션은 그대로 두고, 배경음만 다시 섞음 → 편당 몇 초면 끝남(다시 렌더 X)
  - 음량 규칙은 build 스크립트와 동일: 덕킹 없이 항상 일정, 나레이션보다 12dB 아래,
    처음 0.3초 페이드인 / 끝 1.5초 페이드아웃, 곡의 0초 지점부터 사용(BGM_START = 0)

두는 곳: 영상작업 폴더 (편 폴더들이 들어 있는 곳)
  영상작업\
    bgm_swap.py
    mixkit-driving-ambition-32_bgm.mp3      ← 새 BGM
    1. ...\  2. ...\  3. ...\  ...         ← 편 폴더 (build_xxxx.py, narration.wav, {편번호}_final.mp4)

실행 (Git Bash, 영상작업 폴더에서):  python bgm_swap.py
  - 편 폴더마다
    1) 기존 완성본을 {편번호}_final_JuParty2.mp4 로 이름 바꿔 보관(이미 있으면 그대로 둠)
    2) narration.wav + 영상(video_noaudio.mp4, 없으면 기존 완성본의 영상)에 새 BGM을 섞어
       {편번호}_final.mp4 를 새로 만듦
    3) 옛 BGM mp3는 폴더 안 _old_bgm\ 로 옮기고 새 BGM을 복사,
       build 스크립트의 BGM_START 를 0.0 으로 바꿈 → 나중에 build를 다시 돌려도 새 BGM으로 나옴
  - narration.wav 가 없는 폴더, 효과음을 따로 섞는 폴더(1005-01)는 건너뛰고 마지막에 목록을 알려 줌
    → 그 폴더는 새 BGM이 이미 복사돼 있으니  TTS=edge python build_xxxx.py  로 다시 만들면 됨
"""
import os, sys, glob, json, math, shutil, subprocess, re
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.abspath(__file__))
NEW_BGM_NAME = "mixkit-driving-ambition-32_bgm.mp3"
BGM_START = 0.0
BGM_BELOW_DB = 12.0
SR = 24000


def run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")


def duration_of(path):
    try:
        r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path])
        return float(r.stdout.strip())
    except Exception:
        r = subprocess.run(["ffmpeg", "-i", path], capture_output=True, text=True, encoding="utf-8", errors="replace")
        m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
        return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def max_volume(path):
    r = subprocess.run(["ffmpeg", "-i", path, "-af", "volumedetect", "-vn", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"max_volume: ([-\d.]+) dB", r.stderr)
    return float(m.group(1)) if m else None


def speech_db(narr, sr, folder):
    """나레이션이 나오는 구간만의 평균 음량(dBFS). timeline.json이 있으면 문장 구간을 그대로 사용."""
    tl = os.path.join(folder, "timeline.json")
    parts = []
    if os.path.exists(tl):
        try:
            for l in json.load(open(tl, encoding="utf-8")).get("lines", []):
                i0, i1 = int(l["start"] * sr), int((l["start"] + l["dur"]) * sr)
                parts.append(narr[i0:i1])
        except Exception:
            parts = []
    if not parts:   # timeline.json이 없으면 소리가 나는 50ms 구간만 모음
        win = int(0.05 * sr)
        for i in range(0, len(narr) - win, win):
            w = narr[i:i + win]
            if np.sqrt(np.mean(w ** 2)) > 10 ** (-40 / 20):
                parts.append(w)
    sp = np.concatenate(parts) if parts else narr
    return 20 * math.log10(np.sqrt(np.mean(sp ** 2)) + 1e-9)


def swap(folder, new_bgm):
    finals = [p for p in glob.glob(os.path.join(folder, "*_final.mp4"))]
    if not finals:
        return None
    final = finals[0]
    ep = os.path.basename(final)[:-len("_final.mp4")]
    narr_p = os.path.join(folder, "narration.wav")

    # 새 BGM 복사 + 옛 BGM 보관 + build 스크립트 BGM_START=0 (나중에 build를 다시 돌릴 때 대비)
    old_dir = os.path.join(folder, "_old_bgm")
    for b in glob.glob(os.path.join(folder, "*bgm.mp3")):
        if os.path.basename(b) != NEW_BGM_NAME:
            os.makedirs(old_dir, exist_ok=True)
            shutil.move(b, os.path.join(old_dir, os.path.basename(b)))
    shutil.copy2(new_bgm, os.path.join(folder, NEW_BGM_NAME))
    for bs in glob.glob(os.path.join(folder, "build_*.py")):
        src = open(bs, encoding="utf-8").read()
        new = re.sub(r"^BGM_START\s*=\s*[\d.]+", "BGM_START = 0.0   # 2026-10-12 새 BGM(Driving Ambition)은 0초부터",
                     src, flags=re.M)
        if new != src:
            open(bs, "w", encoding="utf-8").write(new)

    if not os.path.exists(narr_p):
        return {"ep": ep, "folder": folder, "skip": "narration.wav 없음"}
    # 효과음(SFX)을 나레이션과 따로 섞는 편(1005-01)은 BGM만 다시 섞으면 효과음이 빠짐 → build 재실행
    for bs in glob.glob(os.path.join(folder, "build_*.py")):
        if "SFX" in open(bs, encoding="utf-8").read():
            return {"ep": ep, "folder": folder, "skip": "효과음을 따로 섞는 편(효과음이 빠지지 않게 build 재실행 필요)"}

    backup = os.path.join(folder, f"{ep}_final_JuParty2.mp4")
    if not os.path.exists(backup):
        os.replace(final, backup)
    raw = os.path.join(folder, "video_noaudio.mp4")
    vsrc = raw if os.path.exists(raw) else backup
    total = duration_of(vsrc)

    narr, sr = sf.read(narr_p, dtype="float32")
    if narr.ndim > 1:
        narr = narr.mean(axis=1)
    n_db = speech_db(narr, sr, folder)

    probe = os.path.join(folder, "bgm_probe.wav")
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(BGM_START), "-i", new_bgm, "-t", f"{total:.3f}",
         "-ac", "1", "-ar", str(SR), probe])
    b, _ = sf.read(probe, dtype="float32")
    b_db = 20 * math.log10(np.sqrt(np.mean(b ** 2)) + 1e-9)
    gain = (n_db - BGM_BELOW_DB) - b_db
    fo = total - 1.5

    run(["ffmpeg", "-y", "-loglevel", "error", "-i", vsrc, "-i", narr_p,
         "-ss", str(BGM_START), "-i", new_bgm, "-filter_complex",
         f"[1:a]aresample=48000,apad[n];[2:a]aresample=48000,atrim=0:{total:.3f},volume={gain:.2f}dB,"
         f"afade=t=in:st=0:d=0.3,afade=t=out:st={fo:.3f}:d=1.5[b];"
         f"[n][b]amix=inputs=2:normalize=0:duration=shortest,atrim=0:{total:.3f}[a]",
         "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", "-shortest", final])

    tl = os.path.join(folder, "timeline.json")
    if os.path.exists(tl):
        try:
            d = json.load(open(tl, encoding="utf-8"))
            d["bgm"] = NEW_BGM_NAME; d["bgm_start"] = BGM_START; d["bgm_gain_db"] = gain
            json.dump(d, open(tl, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        except Exception:
            pass
    return {"ep": ep, "folder": folder, "total": duration_of(final), "max": max_volume(final),
            "narr_db": n_db, "gain": gain}


def main():
    new_bgm = os.path.join(ROOT, NEW_BGM_NAME)
    if not os.path.exists(new_bgm):
        cand = sorted(glob.glob(os.path.join(ROOT, "*driving*ambition*.mp3")))
        if not cand:
            sys.exit(f"새 BGM 파일이 없습니다 → 이 스크립트와 같은 폴더에 {NEW_BGM_NAME} 를 두세요")
        shutil.copy2(cand[0], new_bgm)
    folders = sorted(d for d in glob.glob(os.path.join(ROOT, "*")) if os.path.isdir(d))
    if len(sys.argv) > 1:   # 특정 편만: python bgm_swap.py "8. 폴더이름"
        folders = [os.path.join(ROOT, a) if not os.path.isabs(a) else a for a in sys.argv[1:]]
    done, skipped = [], []
    for f in folders:
        r = swap(f, new_bgm)
        if r is None:
            continue
        name = os.path.basename(f)
        if "skip" in r:
            skipped.append(r); print(f"⚠ {name}: {r['skip']} — 건너뜀 (새 BGM은 복사해 둠)")
        else:
            done.append(r)
            print(f"✔ {name}: {r['ep']}_final.mp4  길이 {r['total']:.2f}초, 최대 {r['max']} dB, "
                  f"BGM {r['gain']:+.1f} dB 적용")
    print(f"\n완료 {len(done)}편 / 건너뜀 {len(skipped)}편")
    for r in skipped:
        b = [os.path.basename(p) for p in glob.glob(os.path.join(r["folder"], "build_*.py"))]
        print(f"  - {os.path.basename(r['folder'])}: 이 폴더에서  TTS=edge python {b[0] if b else 'build_xxxx.py'}  실행")
    print("옛 완성본은 각 폴더에 *_final_JuParty2.mp4 로 남아 있습니다(확인 후 지워도 됨).")


if __name__ == "__main__":
    main()

"""완성 영상의 끊김 검사. 사용: python 끊김검사.py 영상.mp4 [영상2.mp4 ...]   (ffmpeg, numpy 필요)
컷마다 잰다.  반복 = 앞 프레임과 거의 똑같은 프레임 수,  박자 = 움직임 크기가 2~5프레임마다 규칙적으로 튀는 정도(1.0이 고름).
합격: 반복 0, 박자 1.15 이하. 원래 멈춰 있는 화면은 '정지'로 표시하니 눈으로 확인한다."""
import subprocess, sys
import numpy as np
W, H = 270, 480
def load(f):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W)
bad_all = False
for f in sys.argv[1:]:
    a = load(f)
    d = np.array([np.abs(a[i + 1].astype(np.int16) - a[i]).mean() for i in range(len(a) - 1)])
    near = lambda i: np.median(np.r_[d[max(0, i - 8):i], d[i + 1:i + 9]])
    cuts = [0] + [i + 1 for i in range(len(d)) if d[i] > 25 and d[i] > 5 * near(i)] + [len(a)]
    print("==", f, len(a), "프레임,", len(cuts) - 1, "컷")
    for n, (s, e) in enumerate(zip(cuts, cuts[1:]), 1):
        x = d[s:e - 1]
        if len(x) < 10: continue
        loc = np.array([np.median(x[max(0, i - 6):i + 7]) for i in range(len(x))])
        hi = np.array([min(np.percentile(x[max(0, i - 5):i] if i else x[:1], 60), np.percentile(x[i + 1:i + 6] if i + 1 < len(x) else x[-1:], 60)) for i in range(len(x))])
        dup = np.where((x < 0.15 * hi) & (hi > 0.8))[0]
        beat = 1.0
        r = x / np.maximum(np.convolve(np.pad(x, 6, mode="edge"), np.ones(13) / 13, "valid"), 0.3)
        for p in (2, 3, 4, 5):
            m = [r[k::p].mean() for k in range(p)]
            beat = max(beat, max(m) / max(np.median(m) if p > 2 else min(m), 0.05))
        still = np.median(x) < 0.3
        ok = len(dup) == 0 and beat <= 1.15
        bad_all |= not ok and not still
        print(f"컷{n:2d} {s/30:5.1f}~{e/30:5.1f}초  반복 {len(dup):2d}  박자 {beat:4.2f}  {'정지?' if still else '합격' if ok else '불합격'}" + (f"  반복 위치 {[float(round((s+i+1)/30,2)) for i in dup[:6]]}" if len(dup) else ""))
sys.exit(1 if bad_all else 0)

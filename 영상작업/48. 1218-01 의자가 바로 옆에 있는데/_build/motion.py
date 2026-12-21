# 클립별 움직임 양: 0.25초 칸마다 프레임 차이 평균 (0~255, 180x320로 줄여서)
import subprocess, numpy as np, sys
def frames(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "scale=180:320,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, 320, 180).astype(np.float32)
for c in sys.argv[1:]:
    f = frames(f"1218-01_{c}.mp4"); d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    win = [d[i:i + 4].mean() for i in range(0, len(d), 4)]
    print(f"{c:4s}", " ".join("%4.1f" % w for w in win))

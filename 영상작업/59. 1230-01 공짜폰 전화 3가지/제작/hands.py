# 앵커 손 고치기 (앵커 클립을 새로 뽑았을 때 build.py clips 전에 한 번): 손짓이 번지는 앵커의 자막 띠 아래(손 부분)를 x_01의 가만히 모은 손(15~41번째 장, 왕복)으로 바꿔 이름_h.mp4로 저장.
# 이음매(y 940)는 자막 띠가 가린다. 16fps 상태에서 바꿔야 박자 펴기가 얼굴 움직임에 맞춰진다.
import subprocess as P, numpy as np, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H, Y = 720, 1280, 940
rd = lambda f: np.frombuffer(P.run(["ffmpeg", "-v", "error", "-i", f, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(-1, H, W, 3)
A = {n: rd(f"후보v2/{n}.mp4").copy() for n in ("a1_01", "a3_01", "x_01")}
R = A["x_01"][15:42, Y:].copy(); L = len(R); pp = list(range(L)) + list(range(L - 2, 0, -1))
for n, o in (("a1_01", 0), ("a3_01", 8), ("x_01", 16)):
    F = A[n]; print(n, len(F))
    for i in range(len(F)): F[i, Y:] = R[pp[(i + o) % len(pp)]]
    p = P.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "720x1280", "-r", "16", "-i", "-", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", f"후보v2/{n}_h.mp4"], stdin=P.PIPE); p.stdin.write(F.tobytes()); p.stdin.close(); assert p.wait() == 0

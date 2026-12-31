"""가만히 있는 물건 컷(n2, e2): 그림을 한 장씩 조금씩 당겨 30fps 클립으로. 사람·손이 끼어드는 클립 대신 쓴다."""
import os, subprocess, cv2, numpy as np
H = os.path.dirname(os.path.abspath(__file__))
for n, f, z0, z1, cy in (("n5", 90, 1.0, 1.06, .5), ("s1", 49, 1.0, 1.06, .5), ("t2", 40, 1.0, 1.04, .5), ("t5", 50, 1.0, 1.05, .55), ("e2", 48, 1.0, 1.04, .5)):
    a = cv2.imdecode(np.fromfile(os.path.join(H, "그림", n + ".png"), np.uint8), 1); h, w = a.shape[:2]; out = os.path.join(H, "후보v2", n + "_01.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "720x1280", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(f):
        z = z0 * (z1 / z0) ** (i / (f - 1)) * 720 / w; M = np.float32([[z, 0, 360 - z * w / 2], [0, z, 1280 * cy - z * h * cy]]); p.stdin.write(cv2.warpAffine(a, M, (720, 1280), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).tobytes())
    p.stdin.close(); p.wait(); print(out)

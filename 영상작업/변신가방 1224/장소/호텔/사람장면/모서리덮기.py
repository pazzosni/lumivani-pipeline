# -*- coding: utf-8 -*-
"""카메라가 고정된 영상에서 정해진 네모 안을 첫 장으로 덮는다(가장자리는 부드럽게). python 모서리덮기.py 입력 출력 "x0,y0,x1,y1" """
import cv2, sys, numpy as np, subprocess
c = cv2.VideoCapture(sys.argv[1]); x0, y0, x1, y1 = map(int, sys.argv[3].split(",")); o, a = c.read(); H, W = a.shape[:2]
m = np.zeros((H + 80, W + 80), np.float32); m[(y0 if y0 else -40) + 40:(y1 if y1 < H else H + 40) + 40, (x0 if x0 else -40) + 40:(x1 if x1 < W else W + 40) + 40] = 1; m = cv2.GaussianBlur(m, (0, 0), 12)[40:-40, 40:-40, None]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", "-bf", "0", sys.argv[2]], stdin=subprocess.PIPE); f = a
while o: p.stdin.write((f * (1 - m) + a * m + .5).astype(np.uint8).tobytes()); o, f = c.read()
p.stdin.close(); p.wait()

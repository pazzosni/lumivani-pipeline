# -*- coding: utf-8 -*-
"""t2_03의 두드림(10~16번 프레임, 발끝이 휴대폰 뒤에 가려진 구간)을 왕복시켜 톡톡톡 두드리는 컷(t2_06)을 만듦. 속도는 원본 그대로"""
import subprocess, numpy as np
W,H=720,1280
r=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i","후보v2/t2_03.mp4","-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout,np.uint8).reshape(-1,H,W,3)
s=([10,11,12,13,14,15,16,15,14,13,12,11]*4)[:37]
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","16","-i","-","-c:v","libx264","-crf","10","-pix_fmt","yuv420p","후보v2/t2_06.mp4"],input=r[s].tobytes(),check=True); print(len(s))

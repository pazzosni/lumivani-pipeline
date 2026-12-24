# -*- coding: utf-8 -*-
"""잘 나온 짧은 동작 구간의 프레임을 왕복시켜 동작이 이어지게 함(속도는 원본 그대로). python pingpong.py 원본 새이름 0-22,21-17,18-22"""
import subprocess, sys, numpy as np
W,H=720,1280; a,b,q=sys.argv[1:4]
r=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",f"후보v2/{a}.mp4","-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout,np.uint8).reshape(-1,H,W,3)
s=[]
for p in q.split(","): x,y=map(int,p.split("-")); s+=list(range(x,y+1)) if x<=y else list(range(x,y-1,-1))
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","16","-i","-","-c:v","libx264","-crf","10","-pix_fmt","yuv420p",f"후보v2/{b}.mp4"],input=r[s].tobytes(),check=True); print(b,len(s),"장")

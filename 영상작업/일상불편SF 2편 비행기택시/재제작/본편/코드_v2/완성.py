# -*- coding: utf-8 -*-
"""고른 컷을 순서대로 이어 확인판을 만든다. python 코드_v2/완성.py   (30fps 그대로, 복제·속도 변경 없음. 색은 컷마다 밝기·대비만 맞춘다)"""
import subprocess, json, sys
C = json.load(open("코드_v2/완성.json", encoding="utf-8")); o = "확인판_v2"; inp = []; f = ""; at = 0; cuts = []
for i, c in enumerate(C):
    a, b = c.get("from", 0), c.get("to", 81); inp += ["-i", c["file"]]; g = c.get("eq", ""); g = g + "," if g else ""
    f += "[%d:v]trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS,%sscale=1080:1920:flags=lanczos,setsar=1,unsharp=3:3:0.3[v%d];" % (i, a, b, g, i)
    print(c["cut"], "시작 프레임", at, "길이", b - a, c["file"]); cuts.append(at); at += b - a
cuts.append(at); f += "".join("[v%d]" % i for i in range(len(C))) + "concat=n=%d:v=1:a=0,noise=c0s=3:c0f=t[o]" % len(C)
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", f, "-map", "[o]", "-r", "30", "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", o + ".mp4"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", o + ".mp4", "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", o + "_휴대폰용.mp4"], check=True)
print("전체", at, "프레임 %.1f초" % (at / 30)); print(",".join(map(str, cuts)))

"""30fps 보간 방식 비교: 볼 밀기 빠른 구간"""
import subprocess
for n,f in (("mci","minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none"),("dup","fps=30")):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i","후보영상_v2/w3_02.mp4","-vf",f"trim=start=0.25:duration=0.75,setpts=PTS-STARTPTS,{f},crop=720:760:0:40,scale=240:-1,tile=8x3","-frames:v","1",f"preview/itp_{n}.jpg"],check=True)

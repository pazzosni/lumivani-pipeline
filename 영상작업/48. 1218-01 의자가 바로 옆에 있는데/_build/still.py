# 클립 원본 s초 프레임에 overlay를 씌워 확인: still.py 클립파일 원본초 영상시각 출력
import sys, subprocess, os
sys.argv_ = sys.argv; sys.argv = ["x"]
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build_1218 as B
from PIL import Image
src, s, t, out = sys.argv_[1], float(sys.argv_[2]), float(sys.argv_[3]), sys.argv_[4]
r = subprocess.run(["ffmpeg","-loglevel","error","-ss",f"{s:.3f}","-i",src,"-frames:v","1","-vf",f"scale={B.W}:{B.H}:flags=lanczos","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
B.overlay(Image.frombytes("RGB",(B.W,B.H),r), t).save(out, quality=85)

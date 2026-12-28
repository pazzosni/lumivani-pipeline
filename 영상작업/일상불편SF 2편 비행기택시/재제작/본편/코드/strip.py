"""영상의 프레임을 펼친다. python strip.py 결과.jpg 간격 칸수 너비 영상 [시작 끝] [크롭 x,y,w,h]"""
import sys, subprocess
o, st, c, w, v = sys.argv[1:6]; a, b = (sys.argv[6:8] if len(sys.argv) > 7 else (0, 99999)); cr = sys.argv[8].split(",") if len(sys.argv) > 8 else None
n = (min(int(b), 80) - int(a)) // int(st) + 1
vf = "select='between(n,%s,%s)*not(mod(n-%s,%s))'" % (a, b, a, st) + (",crop=%s:%s:%s:%s" % (cr[2], cr[3], cr[0], cr[1]) if cr else "") + ",scale=%s:-2,tile=%sx%d" % (w, c, -(-n // int(c)))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", vf, "-fps_mode", "vfr", "-frames:v", "1", "-q:v", "3", o], check=True)

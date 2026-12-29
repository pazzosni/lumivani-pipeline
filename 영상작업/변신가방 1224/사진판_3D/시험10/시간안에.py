# 정한 시각 전까지만 새 작업을 시작한다: python 시간안에.py HH:MM 작업.json...(img:/vid:)
import sys,json,subprocess,datetime,os
H=os.path.dirname(os.path.abspath(__file__)); end=sys.argv[1]
for a in sys.argv[2:]:
    kind,f=a.split(":",1)
    if datetime.datetime.now().strftime("%H:%M")>=end: print("시간 지나 시작 안 함",f,flush=True); continue
    print(datetime.datetime.now().strftime("%H:%M:%S"),f,flush=True)
    subprocess.run([sys.executable,"-X","utf8","-u",os.path.join(H,"t10.py"),kind,f],cwd=H)
print("끝",datetime.datetime.now().strftime("%H:%M:%S"))

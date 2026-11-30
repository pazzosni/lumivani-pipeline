# 사용: python3 _g.py 이름 [기다릴 초]  → 다운로드 폴더의 가장 새 미사용 파일을 그 이름으로 저장(+ _chk.jpg)
import sys,os,glob,time,subprocess
D=os.path.dirname(os.path.abspath(__file__)); DL=os.path.expanduser('~/mnt/Downloads'); n=sys.argv[1]; w=float(sys.argv[2]) if len(sys.argv)>2 else 14
time.sleep(w)
for _ in range(12):
    have={os.path.getsize(f) for f in glob.glob(D+'/1119-01_*.jpg')+glob.glob(D+'/delete/*.jpg')}
    fs=sorted([f for f in glob.glob(DL+'/*.tmp')+glob.glob(DL+'/*_2K.jpg') if os.path.getmtime(f)>time.time()-600 and os.path.getsize(f) not in have and os.path.getsize(f)>50000], key=os.path.getmtime)
    if fs:
        s=os.path.getsize(fs[-1]); time.sleep(2)
        if os.path.exists(fs[-1]) and os.path.getsize(fs[-1])==s: break
    time.sleep(3)
else: sys.exit('새 파일 없음')
print(len(fs),'new'); subprocess.run([sys.executable,os.path.join(D,'_grab3.py'),f'{s}={n}'])

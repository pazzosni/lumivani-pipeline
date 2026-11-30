# 사용: python3 _grab3.py 크기=이름 ...  (예: 373672=s1a)  → 다운로드 폴더에서 그 바이트 크기의 파일을 찾아 이름 붙여 복사 + _chk.jpg
#       python3 _grab3.py           → 아직 안 쓴 새 파일 목록만 보여 줌(이미 저장한 그림과 크기가 같은 파일은 제외)
import sys, os, glob, shutil, subprocess, time
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); DL=os.path.expanduser('~/mnt/Downloads')
have={os.path.getsize(f) for f in glob.glob(D+'/1117-01_*.jpg')+glob.glob(D+'/delete/*.jpg')}
fs=sorted([f for f in glob.glob(DL+'/*.tmp')+glob.glob(DL+'/*_2K.jpg') if os.path.getmtime(f)>time.time()-7200 and os.path.getsize(f) not in have], key=os.path.getmtime)
print('new:',[(os.path.basename(f)[:14], time.strftime('%T',time.localtime(os.path.getmtime(f))), os.path.getsize(f)) for f in fs])
names=[]; ims=[]
for a in sys.argv[1:]:
    sz,n=a.split('='); f=[x for x in fs if os.path.getsize(x)==int(sz)][0]
    im=Image.open(f); im.load(); assert im.size==(1536,2752), im.size
    shutil.copyfile(f, os.path.join(D,f'1117-01_{n}.jpg')); ims.append(im); names.append(n)
if ims:
    w=640 if len(ims)<=2 else 420; h=int(w*2752/1536)
    s=Image.new('RGB',(w*len(ims),h))
    for i,im in enumerate(ims): s.paste(im.resize((w,h)),(i*w,0))
    s.save(os.path.join(D,'_chk.jpg'),quality=85)
    subprocess.run([sys.executable, os.path.join(D,'_mark.py')]+names); print('saved',names)

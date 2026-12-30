"""pass → smoke → base 를 하나씩(낮은 우선순위). 메이플이 꺼지거나 오류가 나면 이 렌더만 멈춘다"""
import subprocess,time,os,filecmp,sys
P=r'D:\AI\blender_bpy\Scripts\python.exe'; R='list(range(411,486))'
def maple(): return b'MapleStory.exe' in subprocess.run(['tasklist','/FI','IMAGENAME eq MapleStory.exe'],capture_output=True).stdout
def stop(p,why): subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); print('멈춤:',why,time.ctime(),flush=True); sys.exit(3)
for md,d in(('pass','ps'),('smoke','smoke'),('base','hd11')):
    lg=f'r_{md}19.log'; t=time.time(); print(md,'시작',time.ctime(),flush=True)
    with open(lg,'wb') as o: p=subprocess.Popen([P,'r12.py',md,d,'1080',R,'0','1','gpu'],stdout=o,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,creationflags=0x4000)
    while p.poll() is None:
        time.sleep(5)
        if not maple(): stop(p,'메이플 꺼짐')
        s=open(lg,'rb').read().lower()
        for w in(b'traceback',b'out of memory',b'illegal address',b'device lost',b'cuda error',b'optix error'):
            if w in s: stop(p,w.decode())
    print(md,'끝 rc',p.returncode,round(time.time()-t),'초',flush=True)
    if p.returncode: sys.exit(4)
    if md=='pass' and not filecmp.cmp('ps/names.txt','ps_old/names.txt',False): print('names.txt 다름'); sys.exit(5)
n=len(os.listdir('hd11')); print('base 장수',n,time.ctime()); sys.exit(0 if n==75 else 6)

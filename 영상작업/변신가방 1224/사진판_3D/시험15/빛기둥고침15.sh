# 걷는 영상이 끝난 뒤: 493~502는 빛기둥 없이, 491·492는 켠 장과 끈 장을 섞어 서서히 끈다 → 다시 묶기 → 비교 장
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; W=D:/AI/blender_bpy/Scripts/python.exe
[ "$(curl -s http://127.0.0.1:8188/queue)" = '{"queue_running": [], "queue_pending": []}' ] && curl -s -X POST -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}' http://127.0.0.1:8188/free; sleep 15
HB=1 $B low.py $W r12.py base 빛기둥끔 1080 "range(491,503)" 0 1 gpu > r_빛기둥.log 2>&1; grep Traceback r_빛기둥.log; [ $(ls 빛기둥끔 | wc -l) = 12 ] || exit 1
[ -d hd11_빛기둥전 ] || { mkdir hd11_빛기둥전; for f in $(seq 491 502); do cp hd11/0$f.png hd11_빛기둥전/; done; }
$B -c "
import cv2,numpy as np
r=lambda p:cv2.imdecode(np.fromfile(p,'u1'),1).astype('f4')
for f in range(491,503):
    a={491:.67,492:.33}.get(f,0.); x=r(f'hd11_빛기둥전/{f:04d}.png')*a+r(f'빛기둥끔/{f:04d}.png')*(1-a)
    for d in('hd11','hd12'): cv2.imencode('.png',x.round().astype('u1'))[1].tofile(f'{d}/{f:04d}.png')
"
mv v15_무음.mp4 v15_무음_첫판.mp4 2>/dev/null
bash 마무리15.sh > 로그_마무리15.txt 2>&1; cat 로그_마무리15.txt
$B low.py $W 쌍마무리15.py > 로그_쌍15.txt 2>&1; cat 로그_쌍15.txt; date +%T

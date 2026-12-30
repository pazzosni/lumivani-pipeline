# 492~502: 앞바퀴 유지해서 다시 렌더 → 다시 묶기 → 비교 장
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; W=D:/AI/blender_bpy/Scripts/python.exe
HB=1 $B low.py $W 바퀴유지15.py base 바퀴유지 1080 "range(492,503)" 0 1 gpu > r_바퀴1.log 2>&1
$B low.py $W 바퀴유지15.py base 바퀴유지_빛켬 1080 "[492]" 0 1 gpu > r_바퀴2.log 2>&1
OFF=V $B low.py $W 바퀴유지15.py base 바퀴유지_V끔 1080 "[500]" 0 1 gpu > r_바퀴3.log 2>&1
grep Traceback r_바퀴?.log; [ "$(ls 바퀴유지/*.png 바퀴유지_빛켬/*.png 바퀴유지_V끔/*.png | wc -l)" = 13 ] || exit 1
[ -d hd11_바퀴전 ] || { mkdir hd11_바퀴전; for f in $(seq 492 502); do cp hd11/0$f.png hd11_바퀴전/; done; cp 끔바탕/V/0500.png hd11_바퀴전/V끔_0500.png; }
cp 바퀴유지_V끔/0500.png 끔바탕/V/0500.png
$B -c "
import cv2,numpy as np
r=lambda p:cv2.imdecode(np.fromfile(p,'u1'),1).astype('f4')
for f in range(492,503):
    x=r(f'바퀴유지/{f:04d}.png')
    if f==492: x=x*.67+r('바퀴유지_빛켬/0492.png')*.33
    for d in('hd11','hd12'): cv2.imencode('.png',x.round().astype('u1'))[1].tofile(f'{d}/{f:04d}.png')
"
mv v15_무음.mp4 v15_무음_둘째판.mp4
bash 마무리15.sh > 로그_마무리15.txt 2>&1; tail -3 로그_마무리15.txt
$B low.py $W 쌍마무리15.py > 로그_쌍15.txt 2>&1; grep "V 500" 로그_쌍15.txt; tail -1 로그_쌍15.txt
$B low.py $W 튀는장15c.py > 로그_튀는장15c_고친뒤.txt 2>&1; head -30 로그_튀는장15c_고친뒤.txt; date +%T

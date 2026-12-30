# 고친 재질로 다시: 김·물방울(51~121), 바퀴(160~491), 물방울(542~563). 예전 것은 hd11_1차, smoke_1차
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; mkdir -p hd11_1차 smoke_1차
F="[f for f in range(33,605) if 51<=f<=121 or 160<=f<=491 or 542<=f<=563]"
$B -c "
import os,shutil
for d,L in(('hd11',$F),('smoke',range(51,122))):
    for f in L:
        p=f'{d}/{f:04d}.png'; q=f'{d}_1차/{f:04d}.png'
        if os.path.exists(p) and not os.path.exists(q): shutil.move(p,q)"
$B r12.py smoke smoke 1080 "range(51,122)" 0 1 gpu > r_smoke3.log 2>&1 & sleep 30
for i in 0 1 2; do $B r12.py base hd11 1080 "$F" $i 3 gpu > r_base3_$i.log 2>&1 & [ $i -lt 2 ] && sleep 30; done; wait
ls hd11/*.png | wc -l; ls smoke/*.png | wc -l; grep -lE "Traceback|ut of memory" r_smoke3.log r_base3_?.log; true

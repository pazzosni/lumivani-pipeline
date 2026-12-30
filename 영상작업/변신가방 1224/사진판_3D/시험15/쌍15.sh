# 끈 장의 바탕. 한 번에 하나씩
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; W=D:/AI/blender_bpy/Scripts/python.exe
$B low.py $W ab15.py base 끔바탕/M 1080 "[79,197,545]" 0 1 gpu > r_쌍15M.log 2>&1
for t in V:500,585 N:300,392 A:228,392 D:202,228 H:228,392; do c=${t%%:*}; OFF=$c $B low.py $W r12.py base 끔바탕/$c 1080 "[${t#*:}]" 0 1 gpu > r_쌍15$c.log 2>&1; done
ls 끔바탕/*/*.png | wc -l; grep -lE "Traceback|ut of memory" r_쌍15*.log; true

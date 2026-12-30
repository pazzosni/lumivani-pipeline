# 시험 장 7장 + 252~357·358~485 열쇠를 한 번에 하나씩
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; W=D:/AI/blender_bpy/Scripts/python.exe
$B low.py $W r12.py base 시험a 1080 "[322,345,392,500,512,545,585]" 0 1 gpu > r_시험a.log 2>&1
ls 시험a; grep -lE "Traceback|ut of memory" r_시험a.log; true

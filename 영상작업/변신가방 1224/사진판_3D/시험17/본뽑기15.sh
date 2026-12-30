# 바탕 252~604(353장) 1080. 한 번에 하나, 낮은 우선순위. 옛 장은 hd11_옛 으로 옮긴다. 끊겨도 다시 실행하면 이어진다
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; W=D:/AI/blender_bpy/Scripts/python.exe
if [ ! -d hd11_옛 ]; then mkdir hd11_옛 hd12_옛; for f in $(seq 252 604); do mv hd11/0$f.png hd11_옛/; mv hd12/0$f.png hd12_옛/; done; fi
$B low.py $W r12.py base hd11 1080 "range(252,605)" 0 1 gpu > r_base15.log 2>&1
ls hd11/*.png | wc -l; grep -E "Traceback|ut of memory" r_base15.log; date +%T

# 바탕 렌더를 3개로 나눠 60초 간격으로 시작 (동시에 시작하면 tex.png 를 서로 쓰려다 멈춘다)
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe
for i in 0 1 2; do $B r12.py base hd11 1080 "range(33,605)" $i 3 gpu > r_base$i.log 2>&1 & [ $i -lt 2 ] && sleep 60; done; wait
ls hd11/*.png | wc -l; grep -lE "Traceback|out of memory" r_base?.log

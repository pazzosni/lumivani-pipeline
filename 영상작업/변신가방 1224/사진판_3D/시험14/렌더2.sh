# 연기 1개 + 바탕 3개. 시작만 35초씩 띄운다
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe
$B r12.py smoke smoke 1080 "range(33,605)" 0 1 gpu > r_smoke.log 2>&1 & sleep 35
for i in 0 1 2; do $B r12.py base hd11 1080 "range(33,605)" $i 3 gpu > r_base$i.log 2>&1 & [ $i -lt 2 ] && sleep 35; done; wait
ls hd11/*.png | wc -l; ls smoke/*.png | wc -l; grep -lE "Traceback|ut of memory" r_smoke.log r_base?.log

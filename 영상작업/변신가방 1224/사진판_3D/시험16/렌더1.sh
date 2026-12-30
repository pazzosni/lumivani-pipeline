# 열쇠 장 2개 + 부품 자리표 2개. 시작만 35초씩 띄운다(시작할 때 tex.png 를 함께 쓰기 때문)
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe
K=[$(ls ../시험12/key | sed 's/\.png//;s/^0*//' | paste -sd,)]
$B r12.py key key 1080 "$K" 0 2 gpu > r_key0.log 2>&1 & sleep 35
$B r12.py key key 1080 "$K" 1 2 gpu > r_key1.log 2>&1 & sleep 35
$B r12.py pass ps 1080 "range(33,605)" 0 2 gpu > r_pass0.log 2>&1 & sleep 35
$B r12.py pass ps 1080 "range(33,605)" 1 2 gpu > r_pass1.log 2>&1 & wait
ls key | wc -l; ls ps/*.exr | wc -l; grep -lE "Traceback|out of memory|Out of memory" r_*.log

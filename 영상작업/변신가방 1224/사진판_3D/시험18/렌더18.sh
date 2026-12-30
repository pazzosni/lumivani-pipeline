set -e
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"; R="list(range(78,107))+list(range(197,202))"
date; $L r12.py pass ps 1080 "list(range(197,202))" 0 1 gpu > r_ps18.log 2>&1; cmp ps/names.txt ../시험17/ps_old/names.txt; echo 이름같음; date
$L r12.py smoke smoke 1080 "$R" 0 1 gpu > r_smoke18.log 2>&1; date
$L r12.py base hd11 1080 "$R" 0 1 gpu > r_base18.log 2>&1; [ $(ls hd11 | wc -l) = 34 ]; date; echo 렌더끝

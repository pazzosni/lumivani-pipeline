# 5090: 한 번에 하나, 낮은 우선순위. 끊겨도 다시 실행하면 이어진다
set -e
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"
date; $L r12.py base hd11 1080 "range(76,116)" 0 1 gpu > r_base16a.log 2>&1
$L r12.py smoke smoke 1080 "range(76,116)" 0 1 gpu > r_smoke16.log 2>&1; date; touch 끝_앞.flag
$L r12.py base hd11 1080 "range(486,605)" 0 1 gpu > r_base16b.log 2>&1
[ $(ls hd11 | wc -l) = 159 ]; date; touch 끝_뒤.flag; echo 렌더끝

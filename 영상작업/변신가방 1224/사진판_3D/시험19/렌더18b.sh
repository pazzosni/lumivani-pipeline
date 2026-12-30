set -e
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"; R="list(range(97,103))+list(range(205,212))"
free(){ [ "$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 4000 ] || { echo 메모리참; nvidia-smi; exit 3; }; }
free; date; $L r12.py pass ps 1080 "$R" 0 1 gpu > r_ps18c.log 2>&1; cmp ps/names.txt ps_old/names.txt; echo 이름같음; date
$L r12.py smoke smoke 1080 "$R" 0 1 gpu > r_smoke18c.log 2>&1; date
$L r12.py base hd11 1080 "$R" 0 1 gpu > r_base18c.log 2>&1; date; echo 렌더끝

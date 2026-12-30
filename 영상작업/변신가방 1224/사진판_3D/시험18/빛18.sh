# bash 빛18.sh "목록" : fx13 6개 동시, 낮은 우선순위
set -e
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"
ps=(); for k in 0 1 2 3 4 5; do $L fx13.py hd12 hd18L $k 6 "$1" & ps+=($!); done; for p in "${ps[@]}"; do wait $p; done; echo fx끝; date

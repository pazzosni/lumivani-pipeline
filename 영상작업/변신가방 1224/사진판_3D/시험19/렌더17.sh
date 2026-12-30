# 5090: 한 번에 하나, 낮은 우선순위. 설정은 렌더16.sh와 같음(폭 1080, gpu). 끊겨도 다시 실행하면 이어진다.  bash 렌더17.sh 확인|전부
set -e
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"; FR="list(range(78,91))+list(range(117,293))"
date
if [ "$1" = 확인 ]; then $L r12.py base hd11 1080 "[82,156,211,224]" 0 1 gpu > r_시험17.log 2>&1; date; echo 확인끝; exit; fi
$L r12.py pass ps 1080 "$FR" 0 1 gpu > r_ps17.log 2>&1; cmp ps/names.txt ps_old/names.txt; echo 번호판끝 이름같음; date
$L r12.py smoke smoke 1080 "$FR" 0 1 gpu > r_smoke17.log 2>&1; date; touch 끝_앞.flag
$L r12.py base hd11 1080 "$FR" 0 1 gpu > r_base17.log 2>&1
[ $(ls hd11 | wc -l) = 189 ]; date; touch 끝_뒤.flag; echo 렌더끝

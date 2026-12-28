# 차례.sh "컷 표본" ... : 한 번에 하나씩 렌더한다(그래픽 메모리가 넘치지 않게)
for j in "$@"; do set -- $j; /d/AI/blender_bpy/Scripts/python.exe -X utf8 코드_v2/렌더.py $1 all _작업_v2/r$1 --s $2 2>&1 | grep --line-buffered "그림\|Err\|line" ; echo "끝 $1"; done

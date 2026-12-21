# stills.sh 클립 파일 원본초들... → _build/geo/st_클립_초.jpg, 그리고 타일
c=$1; f=$2; shift 2; L=""
for s in "$@"; do t=$(/d/AI/ComfyUI_windows_portable/python_embeded/python.exe -c "import sys;sys.argv=['x'];sys.path.insert(0,'.');import build_1218 as B;print(B.T('$c',$s))" 2>/dev/null | tail -1)
/d/AI/ComfyUI_windows_portable/python_embeded/python.exe -X utf8 run.py _build/still.py "$f" $s $t _build/geo/st_${c}_$s.jpg; L="$L -i _build/geo/st_${c}_$s.jpg"; done
n=$#; ffmpeg -v error -y $L -filter_complex "$(for i in $(seq 0 $((n-1))); do printf "[$i:v]scale=360:-1[a$i];"; done)$(for i in $(seq 0 $((n-1))); do printf "[a$i]"; done)hstack=inputs=$n" _build/geo/st_$c.jpg

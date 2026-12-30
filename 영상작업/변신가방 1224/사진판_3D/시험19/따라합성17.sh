# 렌더가 끝난 바탕부터 6개씩 나눠 합성(CPU, 낮은 우선순위). 번호판·연기가 다 끝난 뒤에만 시작
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"
for i in $(seq 1 720); do
 grep -qE "Traceback|ut of memory" r_*17.log 2>/dev/null && { echo 렌더오류; exit 1; }
 [ -f 렌더실패.flag ] && { echo 렌더실패; exit 1; }
 [ -f 끝_앞.flag ] || { sleep 5; continue; }
 end=0; [ -f 끝_뒤.flag ] && end=1
 if [ $end = 1 ]; then R=$(ls hd11); else R=$(ls -t hd11 | tail -n +3); fi          # 쓰는 중일 수 있는 최근 두 장은 뺀다
 T=(); for n in $R; do [ -f hd12/$n ] || T+=("$((10#${n%.png}))"); done
 if [ ${#T[@]} -ge 18 ] || { [ $end = 1 ] && [ ${#T[@]} -gt 0 ]; }; then
  F="sorted([$(IFS=,; echo "${T[*]}")])"; ps=(); for k in 0 1 2 3 4 5; do $L comp12.py run hd12 "$F" $k 6 & ps+=($!); done; for p in "${ps[@]}"; do wait $p || { echo 합성오류; exit 1; }; done
 elif [ $end = 1 ]; then echo "합성끝 $(ls hd12 | wc -l)"; date; exit 0; else sleep 5; fi
done; echo 시간초과; exit 1

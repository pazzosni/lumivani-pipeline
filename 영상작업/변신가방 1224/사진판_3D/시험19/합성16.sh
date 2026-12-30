# 3번까지: 76~115 합성(CPU 6개 동시, 낮은 우선순위) → 486~604 바탕 복사 → hd12 572장
set -e
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"
기다림(){ for i in $(seq 1 400); do [ -f $1 ] && return 0; if grep -qE "Traceback|ut of memory" r_*16*.log; then echo 렌더오류; return 1; fi; sleep 10; done; echo "$1 안 옴"; return 1; }
기다림 끝_앞.flag; date; ps=(); for k in 0 1 2 3 4 5; do $L comp12.py run hd12 "range(76,116)" $k 6 & ps+=($!); done; for p in "${ps[@]}"; do wait $p; done
[ $(ls hd12 | wc -l) = 453 ]; echo 합성끝; date
기다림 끝_뒤.flag; for f in $(seq 486 604); do cp hd11/0$f.png hd12/; done
$B -c "
import os; w={f'{f:04d}.png' for f in range(33,605)}; h=set(os.listdir('hd12')); print('장수',len(h),'빠진 장',sorted(w-h),'남는 것',sorted(h-w)); assert w==h"
date; echo 끝

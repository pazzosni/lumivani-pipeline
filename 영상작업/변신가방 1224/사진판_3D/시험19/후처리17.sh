# CPU 6개 동시, 낮은 우선순위: 합성 → fx13 → grade13 → v17_무음.mp4 → 점검판
set -e
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"; FR="list(range(78,91))+list(range(117,293))"
all(){ for p in "${ps[@]}"; do wait $p; done; ps=(); }
ps=(); date; for k in 0 1 2 3 4 5; do $L comp12.py run hd12 "$FR" $k 6 & ps+=($!); done; all; echo 합성끝; date
for k in 0 1 2 3 4 5; do $L fx13.py hd12 hd17L $k 6 "$FR" & ps+=($!); done; all; [ $(ls hd17L | wc -l) = 189 ]; echo fx끝; date
for k in 0 1 2 3 4 5; do $L grade13.py hd17L hd17g $k 6 & ps+=($!); done; all; date
$B -c "
import os; w={f'{f:04d}.png' for f in range(33,605)}; h=set(os.listdir('hd17g')); print('장수',len(h),'빠진 장',sorted(w-h),'남는 것',sorted(h-w)); assert w==h"
$B low.py ffmpeg -n -v error -framerate 30 -start_number 33 -i hd17g/%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 14 -preset medium -colorspace bt709 -color_range tv v17_무음.mp4
$L 점검판17.py; date; ls -la v17_무음.mp4 점검17_*; echo 끝

# CPU 6개 동시, 낮은 우선순위: 합성 → fx13 → grade13 → v19_무음.mp4, 점검19.jpg
set -e
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"; FR="list(range(411,486))"
all(){ for p in "${ps[@]}"; do wait $p; done; ps=(); }
ps=(); date; for k in 0 1 2 3 4 5; do $L comp12.py run hd12 "$FR" $k 6 & ps+=($!); done; all; [ $(ls hd12 | wc -l) = 300 ]; echo 합성끝; date
for k in 0 1 2 3 4 5; do $L fx13.py hd12 hd19L $k 6 "$FR" & ps+=($!); done; all; [ $(ls hd19L | wc -l) = 75 ]; echo fx끝; date
for k in 0 1 2 3 4 5; do $L grade13.py hd19L hd19g $k 6 & ps+=($!); done; all; date
$B -c "
import os; w={f'{f:04d}.png' for f in range(33,605)}; h=set(os.listdir('hd19g')); print('장수',len(h),'빠진 장',sorted(w-h),'남는 것',sorted(h-w)); assert w==h"
$L 판18.py 점검19.jpg hd19g 216 12 "list(range(408,489))" & ps+=($!)
$B low.py ffmpeg -n -v error -framerate 30 -start_number 33 -i hd19g/%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 14 -preset medium -colorspace bt709 -color_range tv v19_무음.mp4 & ps+=($!)
all; date; ls -la v19_무음.mp4 점검19.jpg; echo 끝

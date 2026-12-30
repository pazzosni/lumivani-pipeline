# CPU 뒤처리 6개 동시, 낮은 우선순위: 합성 → fx13 → grade13 → v16_무음.mp4
set -e
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"
run6(){ local ps=(); for k in 0 1 2 3 4 5; do "$@" $k 6 & ps+=($!); done; for p in "${ps[@]}"; do wait $p; done; }
fx6(){ local ps=(); for k in 0 1 2 3 4 5; do $L fx13.py hd12 hd16L $k 6 "$1" & ps+=($!); done; for p in "${ps[@]}"; do wait $p; done; }
기다림(){ for i in $(seq 1 400); do [ -f $1 ] && return 0; sleep 10; done; echo "$1 안 옴"; return 1; }
기다림 끝_앞.flag; date; run6 $L comp12.py run hd12 "range(76,116)"; [ $(ls hd12 | wc -l) = 453 ]; echo 합성끝; date
fx6 "range(33,486)"; [ $(ls hd16L | wc -l) = 453 ]; echo fx앞끝; date
기다림 끝_뒤.flag; for f in $(seq 486 604); do cp hd11/0$f.png hd12/; done; [ $(ls hd12 | wc -l) = 572 ]
fx6 "range(486,605)"; [ $(ls hd16L | wc -l) = 572 ]; echo fx끝; date
run6 $L grade13.py hd16L hd16g; [ $(ls hd16g | wc -l) = 572 ]; date
$B low.py ffmpeg -n -v error -framerate 30 -start_number 33 -i hd16g/%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 14 -preset medium -colorspace bt709 -color_range tv v16_무음.mp4
mkdir -p 쌍16; for f in 0045 0079 0201 0228 0300 0392 0494 0560 0585; do cp hd12/$f.png 쌍16/; done
date; ls -la v16_무음.mp4; echo 끝

# 틈 그늘(ao13) → 전조등 → 색 보정 → v15c_무음.mp4. 낮은 우선순위, 6개씩
set -e
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"
run6(){ local ps=(); for k in 0 1 2 3 4 5; do "$@" $k 6 & ps+=($!); done; for p in "${ps[@]}"; do wait $p; done; }
date; run6 $L ao13.py hd12 hd12c; date; [ $(ls hd12c | wc -l) = 572 ]
$L lamp13.py hd12c hd12cL; [ $(ls hd12cL | wc -l) = 119 ]
mkdir mix15c; for f in $(seq 33 485); do ln hd12c/$(printf %04d $f).png mix15c/; done; for f in $(seq 486 604); do ln hd12cL/0$f.png mix15c/; done
run6 $L grade13.py mix15c hd12cg; date; [ $(ls hd12cg | wc -l) = 572 ]
$B low.py ffmpeg -n -v error -framerate 30 -start_number 33 -i hd12cg/%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 14 -preset medium -colorspace bt709 -color_range tv v15c_무음.mp4
date; ls -la v15c_무음.mp4; echo 끝

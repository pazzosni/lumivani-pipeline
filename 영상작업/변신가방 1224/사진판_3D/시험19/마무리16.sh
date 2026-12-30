# hd16bL → 색 보정 hd16bg → v16_무음.mp4 → 깜박임 검사·점검판. 낮은 우선순위 (ffmpeg 설정은 마무리15c.sh와 같음). v15c 쪽 검사는 _깜15g.txt, _깜15L.txt에 미리 뽑아 둠
set -e
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"
[ $(ls hd16bL | wc -l) = 572 ]; date
ps=(); for k in 0 1 2 3 4 5 6 7 8 9 10 11; do $L grade13.py hd16bL hd16bg $k 12 & ps+=($!); done; for p in "${ps[@]}"; do wait $p; done; date; [ $(ls hd16bg | wc -l) = 572 ]
$B low.py ffmpeg -n -v error -framerate 30 -start_number 33 -i hd16bg/%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 14 -preset medium -colorspace bt709 -color_range tv v16_무음.mp4 & v=$!
$L 점검판16.py & s=$!
$L 깜박임16.py hd12 hd16bg "v16(색 보정 뒤)" > _깜16g.txt & c=$!
$L 깜박임16.py hd12 hd16bL "v16(색 보정 앞)" > _깜16L.txt & d=$!
wait $v; wait $s; wait $c; wait $d; cat _깜16g.txt _깜15g.txt _깜16L.txt _깜15L.txt > 점검16_깜박임.txt; date; ls -la v16_무음.mp4 점검16_*; echo 끝

# 합성(252~485) 뒤: 486~604 바탕 복사 → 전조등 → 색 보정 → 영상. 낮은 우선순위
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe; L="$B low.py D:/AI/blender_bpy/Scripts/python.exe"
for f in $(seq 486 604); do [ -f hd12/0$f.png ] || cp hd11/0$f.png hd12/; done
rm -rf hd12L mix15; $L lamp13.py hd12 hd12L; mkdir mix15; for f in $(seq 33 485); do ln hd12/$(printf %04d $f).png mix15/; done; for f in $(seq 486 604); do ln hd12L/0$f.png mix15/; done
rm -rf hd12g; for k in 0 1 2 3 4 5; do $L grade13.py mix15 hd12g $k 6 & done; wait
ls mix15 | wc -l; ls hd12g | wc -l; rm -rf mix15
$B low.py ffmpeg -y -v error -framerate 30 -start_number 33 -i hd12g/%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 14 -preset medium -colorspace bt709 -color_range tv v15_무음.mp4; ls -la v15_무음.mp4

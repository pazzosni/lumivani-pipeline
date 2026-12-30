# 다시 렌더한 바탕으로 나머지 합성 -> 색 보정 -> 무음 영상
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe
for k in 0 1 2 3 4 5 6 7; do $B comp12.py run hd12 "range(33,605)" $k 8 > 로그_합성$k.txt 2>&1 & done; wait
for k in 0 1 2 3 4 5; do $B grade13.py hd12 hd12g $k 6 & done; wait
ls hd12/*.png | wc -l; ls hd12g/*.png | wc -l; grep -l Traceback 로그_합성?.txt; true

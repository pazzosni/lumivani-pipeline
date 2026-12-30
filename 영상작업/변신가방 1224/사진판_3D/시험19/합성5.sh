export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe
for k in 0 1 2 3 4; do $B comp12.py run hd12 "range(51,411)" $k 5 > 로그_합성5_$k.txt 2>&1 & done; wait; ls hd12 | wc -l; grep -l Traceback 로그_합성5_*; date +%T

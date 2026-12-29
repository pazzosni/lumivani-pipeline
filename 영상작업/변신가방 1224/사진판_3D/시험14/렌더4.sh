# 흠 고친 뒤: 411~480(보닛 위 김 없앰), 486~604(전조등 빛 약하게) 다시 렌더 + 124~485 합성, 색 보정. 옛 장은 *_2차 로 옮긴다
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe
mkdir -p hd11_2차 smoke_2차 hd12_2차 hd12g_2차
for f in $(seq 411 480) $(seq 486 604); do mv hd11/0$f.png hd11_2차/; done
for f in $(seq 411 485); do [ -f smoke/0$f.png ] && mv smoke/0$f.png smoke_2차/; done
for f in $(seq 124 604); do mv hd12/0$f.png hd12_2차/; mv hd12g/0$f.png hd12g_2차/; done
for k in 0 1 2; do $B r12.py base hd11 1080 "list(range(411,481))+list(range(486,605))" $k 3 gpu > r_4차$k.log 2>&1 & sleep 32; done
C=(); for k in 0 1 2 3 4; do $B comp12.py run hd12 "range(124,411)" $k 5 > 로그_합성$k.txt 2>&1 & done
wait
mkdir -p 용어쌍/V_켬_1차; mv 용어쌍/V_켬/0560.png 용어쌍/V_켬_1차/; cp hd11/0560.png 용어쌍/V_켬/
ls hd11/*.png | wc -l
bash 마무리.sh
grep -l Traceback r_4차?.log 로그_합성?.txt; date +%T

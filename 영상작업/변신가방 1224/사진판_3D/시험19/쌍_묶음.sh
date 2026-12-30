# 쌍.py 와 같은 짝. 켬은 한 번에 렌더해 나눠 담고, 끔은 용어마다 한 번씩
export PYTHONUTF8=1; B=/d/AI/blender_bpy/Scripts/python.exe
OFF= $B r12.py base 쌍켬 1080 "[48,79,170,199,240,300,560]" 0 1 gpu > r_쌍켬.log 2>&1
for t in N:199 B:170 R:240 A:300 H:48 D:300 W:300 S:48 P:199,79 V:79,560; do c=${t%%:*}; f=${t#*:}
 mkdir -p 용어쌍/${c}_켬; for x in ${f//,/ }; do cp 쌍켬/$(printf %04d $x).png 용어쌍/${c}_켬/; done
 OFF=$c $B r12.py base 용어쌍/${c}_끔 1080 "[$f]" 0 1 gpu > r_쌍$c.log 2>&1; done
ls 용어쌍/*/*.png | wc -l; grep -lE "Traceback|ut of memory" r_쌍*.log; true

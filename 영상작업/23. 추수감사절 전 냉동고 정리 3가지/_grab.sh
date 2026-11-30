#!/bin/bash
# 사용: bash _grab.sh <그림이름>  → 다운로드 폴더의 가장 새 이미지를 1113-01_<이름>.jpg로 복사하고 (생성함) 표시
D="$(cd "$(dirname "$0")" && pwd)"; DL="$HOME/mnt/Downloads"; n="$1"
f=$(ls -t "$DL"/*.tmp "$DL"/*_2K.jpg 2>/dev/null | head -1)
age=$(( $(date +%s) - $(stat -c %Y "$f") ))
echo "newest: $f (age ${age}s, $(stat -c %s "$f") bytes)"
if [ "$age" -gt 240 ]; then echo "TOO OLD - not copied"; exit 1; fi
python3 - "$f" "$D/1113-01_$n.jpg" "$D/_chk.jpg" <<'PY'
import sys
from PIL import Image
im=Image.open(sys.argv[1]); im.load(); print(im.size, im.format)
assert im.size==(1536,2752), "크기 다름"
import shutil; shutil.copyfile(sys.argv[1], sys.argv[2])
im.resize((640,1147)).save(sys.argv[3], quality=88)
PY
[ $? -eq 0 ] && python3 "$D/_mark.py" "$n" && echo "saved 1113-01_$n.jpg + marked"

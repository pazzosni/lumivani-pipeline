# bash waitclip.sh 최대초 : 새 클립이 나오면(이미 검사한 것 제외) 확대 검사표를 만들고 끝남
PY=/d/AI/ComfyUI_windows_portable/python_embeded/python.exe; e=$((SECONDS+$1)); touch _chk/seen.txt
O=/h/AI/output/lumivani/1223-01v/t3_00001_.mp4
while [ $SECONDS -lt $e ]; do
  [ -f $O ] && [ ! -f 후보v2/t3_01.mp4 ] && sleep 2 && cp $O 후보v2/t3_01.mp4
  new=""; for f in 후보v2/*.mp4; do b=$(basename "$f" .mp4); grep -qx "$b" _chk/seen.txt || new="$new $b"; done
  [ -n "$new" ] && break; sleep 4
done
sleep 1; for b in $new; do case $b in h*) S="0 .1 1 .85 290 6 1";; n1*|t3*|m1*|cta*|ctb*) S="0 .2 1 .8 290 6 2";; *) S=".05 .1 1 .85 260 7 2";; esac
  $PY -X utf8 face.py $b $S; echo $b >> _chk/seen.txt; echo "NEW $b"; done; date

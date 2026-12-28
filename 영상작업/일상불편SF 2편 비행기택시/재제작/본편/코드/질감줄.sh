# 밑그림 계산이 모두 끝난 뒤 4번 앞부분 다시, 3번 문, 질감 입히기, 7번 이륙을 차례로
PY=/d/AI/ComfyUI_windows_portable/python_embeded/python.exe; A=/d/AI/ai-toolkit/env/python.exe
until [ "$(ls _작업/2 2>/dev/null | wc -l)" -ge 81 ]; do sleep 5; done; sleep 8
$A -X utf8 코드/움직임.py 4a all
$A -X utf8 코드/문닫힘.py 1 그림/3_탄뒤끝.png 그림/3_닫힘끝.png all
echo 밑그림끝
for k in 6a 4a 4b 6b 2; do $PY -X utf8 코드/질감.py 코드/t$k.json; done
$PY -X utf8 코드/vid.py 코드/v3.json

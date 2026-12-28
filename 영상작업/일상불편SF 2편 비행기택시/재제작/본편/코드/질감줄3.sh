PY=/d/AI/ComfyUI_windows_portable/python_embeded/python.exe; A=/d/AI/ai-toolkit/env/python.exe
w(){ until grep -q "$1" 로그/질감2.txt; do sleep 4; done; }
sed 's/"t6a"/"t6r"/' 코드/t6a.json > 코드/t6r.json
w 4a끝; $PY -X utf8 코드/질감.py 코드/t4a.json; $PY -X utf8 코드/질감.py 코드/t4c.json
sed "s/\"t6b\"/\"t6c\"/" 코드/t6b.json > 코드/t6c.json
w 6b끝; $PY -X utf8 코드/질감.py 코드/t6c.json
w 6a끝; $PY -X utf8 코드/질감.py 코드/t6r.json
$PY -X utf8 코드/질감.py 코드/t2c.json

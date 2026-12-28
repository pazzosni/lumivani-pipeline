#!/bin/bash
# bash 여럿.sh '코드1' '코드2' ... : 틀 그림 여러 장을 동시에 그린다
PY=/d/AI/ComfyUI_windows_portable/python_embeded/python.exe; for c in "$@"; do $PY -X utf8 코드/장면.py "$c" 2>&1 | grep -v Warn & done; wait

@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
set PY=D:\AI\blender_bpy\Scripts\python.exe
%PY% r12.py key key 1080 "[33,41,49,57,65,73,74,82,90,98,107,115,123,124,135,146,157,168,179,190,201,202,214,226,239,251,252,263,274,286,297,308,309,321,333,345,357,358,368,379,389,400,410,411,422,432,443,453,464,474,485]" 0 1 gpu > r_key.log 2>&1
%PY% r12.py smoke smoke 1080 "range(33,486)" 0 1 gpu > r_smoke.log 2>&1
%PY% r12.py pass ps 1080 "range(33,486)" 0 1 gpu > r_pass.log 2>&1
%PY% r12.py base hd11 1080 "range(33,605)" 0 1 gpu > r_base.log 2>&1

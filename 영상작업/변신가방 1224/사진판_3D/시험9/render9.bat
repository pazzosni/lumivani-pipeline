@echo off
cd /d "%~dp0"
set OUT=hd9
set PYTHONUTF8=1
set PY=D:\AI\blender_bpy\Scripts\python.exe
start "b9_0" /min cmd /c "%PY% film8.py 0 605 3 1080 64 gpu > r0.log 2>&1"
timeout /t 60 /nobreak >nul
start "b9_1" /min cmd /c "%PY% film8.py 1 605 3 1080 64 gpu > r1.log 2>&1"
timeout /t 60 /nobreak >nul
start "b9_2" /min cmd /c "%PY% film8.py 2 605 3 1080 64 gpu > r2.log 2>&1"

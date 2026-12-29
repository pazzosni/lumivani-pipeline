@echo off
cd /d "%~dp0"
set OUT=hd10
set PYTHONUTF8=1
set PY=D:\AI\blender_bpy\Scripts\python.exe
start "b10_0" /min cmd /c "%PY% film10.py 0 605 3 1080 64 gpu > r0.log 2>&1"
timeout /t 60 /nobreak >nul
start "b10_1" /min cmd /c "%PY% film10.py 1 605 3 1080 64 gpu > r1.log 2>&1"
timeout /t 60 /nobreak >nul
start "b10_2" /min cmd /c "%PY% film10.py 2 605 3 1080 64 gpu > r2.log 2>&1"

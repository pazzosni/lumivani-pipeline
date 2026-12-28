@echo off
cd /d "%~dp0"
set OUT=hd8
set PYTHONUTF8=1
set PY=D:\AI\blender_bpy\Scripts\python.exe
start "r8_0" /min cmd /c "%PY% film8.py 0 555 3 1080 64 gpu > r0.log 2>&1"
timeout /t 60 /nobreak >nul
start "r8_1" /min cmd /c "%PY% film8.py 1 555 3 1080 64 gpu > r1.log 2>&1"
timeout /t 60 /nobreak >nul
start "r8_2" /min cmd /c "%PY% film8.py 2 555 3 1080 64 gpu > r2.log 2>&1"

@echo off
cd /d "%~dp0"
set OUT=hd8b
set PYTHONUTF8=1
set PY=D:\AI\blender_bpy\Scripts\python.exe
start "b8_0" /min cmd /c "%PY% film8b.py 0 555 3 1080 64 gpu > b0.log 2>&1"
timeout /t 60 /nobreak >nul
start "b8_1" /min cmd /c "%PY% film8b.py 1 555 3 1080 64 gpu > b1.log 2>&1"
timeout /t 60 /nobreak >nul
start "b8_2" /min cmd /c "%PY% film8b.py 2 555 3 1080 64 gpu > b2.log 2>&1"

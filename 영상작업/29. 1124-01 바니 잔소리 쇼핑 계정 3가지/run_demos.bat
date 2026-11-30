@echo off
rem Re-render the 3 example videos (notebook) - output goes to the example video folder
cd /d "%~dp0"
set "PY=%USERPROFILE%\anaconda3\python.exe"
if not exist "%PY%" set "PY=python"
set "PATH=%USERPROFILE%\anaconda3\Library\bin;%PATH%"
set "PYTHONIOENCODING=utf-8"
"%PY%" make_demos.py %*
pause

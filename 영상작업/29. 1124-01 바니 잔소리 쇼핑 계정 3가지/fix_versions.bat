@echo off
rem Restore versions required by numba / streamlit after setup, then re-check rendering
cd /d "%~dp0"
set "LOG=%~dp0fix_log.txt"
set "PY=%USERPROFILE%\anaconda3\python.exe"
if not exist "%PY%" set "PY=python"
echo [fix start] %date% %time% > "%LOG%"
"%PY%" -m pip install "numpy<2.4" "pillow<13" "protobuf<7" >> "%LOG%" 2>&1
"%PY%" -m pip check >> "%LOG%" 2>&1
"%PY%" -c "import numpy, cv2, PIL, soundfile, kokoro_onnx; print('IMPORT_OK', numpy.__version__, PIL.__version__)" >> "%LOG%" 2>&1
set "PYTHONIOENCODING=utf-8"
"%PY%" make_demos.py demo3 >> "%LOG%" 2>&1
if errorlevel 1 goto fail
echo [RESULT] ALL_OK >> "%LOG%"
goto end
:fail
echo [RESULT] FAIL >> "%LOG%"
:end
echo [fix end] %date% %time% >> "%LOG%"
echo Done. See fix_log.txt. You can close this window.
pause

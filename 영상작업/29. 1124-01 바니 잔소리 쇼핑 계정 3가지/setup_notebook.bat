@echo off
rem LUMIVANI ep29 - make this computer ready to render the demos (notebook or PC) (2026-11-23)
rem versions pinned so numba / streamlit keep working (no --upgrade)
cd /d "%~dp0"
set "LOG=%~dp0setup_log.txt"
echo [setup start] %date% %time% > "%LOG%"

if not exist "final" mkdir "final"
if not exist "_work" mkdir "_work"
echo [folders] final _work OK >> "%LOG%"

set "PY=%USERPROFILE%\anaconda3\python.exe"
if not exist "%PY%" set "PY=python"
echo [python] %PY% >> "%LOG%"
"%PY%" --version >> "%LOG%" 2>&1

echo [pip install] >> "%LOG%"
"%PY%" -m pip install soundfile kokoro-onnx opencv-python-headless scipy "numpy<2.4" "pillow<13" "protobuf<7" >> "%LOG%" 2>&1

set "PATH=%USERPROFILE%\anaconda3\Library\bin;%USERPROFILE%\anaconda3;%USERPROFILE%\anaconda3\Scripts;%PATH%"
where ffmpeg >> "%LOG%" 2>&1
if not errorlevel 1 goto haveff
echo [ffmpeg] not found - installing with conda >> "%LOG%"
call "%USERPROFILE%\anaconda3\Scripts\conda.exe" install -y -c conda-forge ffmpeg >> "%LOG%" 2>&1
:haveff
ffmpeg -version >> "%LOG%" 2>&1

echo [import check] >> "%LOG%"
"%PY%" -c "import numpy, cv2, PIL, soundfile, kokoro_onnx; print('IMPORT_OK')" >> "%LOG%" 2>&1

echo [test render demo3] >> "%LOG%"
set "PYTHONIOENCODING=utf-8"
"%PY%" make_demos.py demo3 >> "%LOG%" 2>&1
if errorlevel 1 goto fail
echo [RESULT] ALL_OK >> "%LOG%"
goto end
:fail
echo [RESULT] FAIL >> "%LOG%"
:end
echo [setup end] %date% %time% >> "%LOG%"
echo.
echo Done. See setup_log.txt. You can close this window.
pause

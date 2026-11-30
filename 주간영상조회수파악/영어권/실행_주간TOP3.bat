@echo off
chcp 65001 > nul
cd /d "%~dp0"
python weekly_top3.py
pause

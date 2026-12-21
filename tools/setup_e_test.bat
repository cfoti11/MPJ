@echo off
cd /d "%~dp0.."
set LOG=%~dp0setup_log.txt
echo START > "%LOG%"
if not exist venv (py -3.12 -m venv venv >> "%LOG%" 2>&1)
venv\Scripts\python -m pip install --upgrade pip >> "%LOG%" 2>&1
venv\Scripts\python -m pip install PySide6 uiautomation pywin32 requests python-osc mss opencv-python numpy >> "%LOG%" 2>&1
echo === DUMP === >> "%LOG%"
venv\Scripts\python tools\uia_dump.py tools\uia_ableton.txt >> "%LOG%" 2>&1
echo FINE >> "%LOG%"
exit

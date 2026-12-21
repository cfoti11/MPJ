@echo off
cd /d "%~dp0.."
venv\Scripts\python tools\uia_dump.py tools\uia_ableton.txt > tools\dump_log.txt 2>&1
exit

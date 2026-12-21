@echo off
cd /d "%~dp0.."
venv\Scripts\python.exe mpj.py > tools\avvio_log.txt 2>&1

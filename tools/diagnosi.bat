@echo off
cd /d "%~dp0"
set LOG=%~dp0diagnosi_log.txt
echo === PYTHON === > "%LOG%"
where python >> "%LOG%" 2>&1
where py >> "%LOG%" 2>&1
python --version >> "%LOG%" 2>&1
py -0p >> "%LOG%" 2>&1
echo === PIP LIST === >> "%LOG%"
python -m pip list >> "%LOG%" 2>&1
echo === OLLAMA === >> "%LOG%"
where ollama >> "%LOG%" 2>&1
ollama list >> "%LOG%" 2>&1
echo === ABLETON === >> "%LOG%"
dir "C:\ProgramData\Ableton" /b >> "%LOG%" 2>&1
dir "C:\ProgramData\Ableton\*" /b /ad >> "%LOG%" 2>&1
tasklist /fi "imagename eq Ableton*" >> "%LOG%" 2>&1
echo === SCREEN === >> "%LOG%"
powershell -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Screen]::AllScreens | ForEach-Object { $_.Bounds; $_.DeviceName }" >> "%LOG%" 2>&1
echo FINE >> "%LOG%"

@echo off
rem ==== Crea la versione installabile di MPJ ====
cd /d "%~dp0.."
set LOG=%~dp0build_log.txt
echo INIZIO > "%LOG%"
venv\Scripts\python -m pip install --upgrade pyinstaller >> "%LOG%" 2>&1
rem genera in anticipo i moduli di Windows UI Automation
venv\Scripts\python -c "import comtypes.client as c; c.GetModule('UIAutomationCore.dll')" >> "%LOG%" 2>&1
rem icona
venv\Scripts\python mpj.py --salva-icona build_tools\mpj.png >> "%LOG%" 2>&1
venv\Scripts\python -c "from PySide6.QtGui import QImage; QImage(r'build_tools\mpj.png').save(r'build_tools\mpj.ico')" >> "%LOG%" 2>&1
if exist build rmdir /s /q build
venv\Scripts\pyinstaller --noconfirm --clean --windowed --name MPJ --icon "%CD%\build_tools\mpj.ico" ^
  --add-data "%CD%\lezioni;lezioni" --add-data "%CD%\jarvis\conoscenza.md;jarvis" ^
  --collect-submodules comtypes --hidden-import win32timezone --hidden-import win32crypt ^
  --exclude-module PySide6.QtWebEngineCore --exclude-module PySide6.QtWebEngineWidgets --exclude-module PySide6.Qt3DCore ^
  --distpath build_tools\dist --workpath build_tools\work --specpath build_tools mpj.py >> "%LOG%" 2>&1
if not exist build_tools\dist\MPJ\MPJ.exe (
  echo ERRORE: exe non creato >> "%LOG%"
  exit /b 1
)
rem pacchetto zip
powershell -NoProfile -Command "Compress-Archive -Force -Path 'build_tools\dist\MPJ\*' -DestinationPath 'build_tools\MPJ-windows.zip'" >> "%LOG%" 2>&1
rem installer (solo se Inno Setup è installato)
set ISCC="%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist %ISCC% %ISCC% build_tools\installer.iss >> "%LOG%" 2>&1
echo FINE >> "%LOG%"
exit

@echo off
rem PointSixPool Miner: starts the miner window with the bundled (signed) Python. Nothing to install.
cd /d "%~dp0app"
if not exist "runtime\python\pythonw.exe" goto missing
if not exist "p6launch.py" goto missing
start "" "runtime\python\pythonw.exe" -B "p6launch.py"
exit /b 0
:missing
echo Some miner files are missing. Right-click the downloaded zip, choose Extract All, then open PointSixPool Miner from the extracted folder.
pause
exit /b 1

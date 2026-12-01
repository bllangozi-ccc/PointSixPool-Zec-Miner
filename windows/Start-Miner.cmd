@echo off
rem PointSixPool Miner v2.0.3 from source or a one-click folder. The miner opens in its own window; closing it stops mining.
setlocal
cd /d "%~dp0"
if exist "runtime\python\python.exe" goto bundled
python -c "import sys;sys.exit(0 if sys.version_info.major == 3 else 1)" >nul 2>&1
if not errorlevel 1 goto use_python
py -3 -c "import sys;sys.exit(0 if sys.version_info.major == 3 else 1)" >nul 2>&1
if not errorlevel 1 goto use_py
echo Python 3 was not found. Use the one-click download from https://pointsixpool.com/point6miner (Python and .NET included),
echo or install Python 3 from https://www.python.org/downloads/windows/ and the .NET 10 x64 runtime, then try again.
pause
exit /b 1
:bundled
"runtime\python\python.exe" -B p6launch.py
set "miner_exit=%errorlevel%"
goto finished
:use_python
python -B p6launch.py
set "miner_exit=%errorlevel%"
goto finished
:use_py
py -3 -B p6launch.py
set "miner_exit=%errorlevel%"
:finished
if not "%miner_exit%"=="0" pause
exit /b %miner_exit%

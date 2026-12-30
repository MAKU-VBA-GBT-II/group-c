@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1
if not errorlevel 1 (
    python -c "import sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
    if not errorlevel 1 goto python
)
where py >nul 2>&1
if errorlevel 1 (
    echo Python 3.10 veya ustu gerekli.
    pause
    exit /b 1
)
py -3 baslat.py --port 0
goto son
:python
python baslat.py --port 0
:son
if errorlevel 1 pause

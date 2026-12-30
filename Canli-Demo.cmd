@echo off
setlocal
cd /d "%~dp0"
powershell -NoProfile -Command "try { if ((Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 http://127.0.0.1:8791/).Content.Contains('id=\"agents\"')) { exit 0 } } catch {}; exit 1"
if not errorlevel 1 (
 start "" "http://127.0.0.1:8791/"
 exit /b
)
if exist ".venv\Scripts\python.exe" (
 ".venv\Scripts\python.exe" canli.py
) else if exist "..\.venv-ajan1\Scripts\python.exe" (
 "..\.venv-ajan1\Scripts\python.exe" canli.py
) else (
 python canli.py
)
if errorlevel 1 pause

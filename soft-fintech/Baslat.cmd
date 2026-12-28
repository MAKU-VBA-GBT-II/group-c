@echo off
setlocal
cd /d "%~dp0"
powershell -NoProfile -Command "try { if ((Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 http://127.0.0.1:8791/).Content.Contains('VBA Bank')) {exit 0} } catch {}; exit 1"
if not errorlevel 1 (
 start "" "http://127.0.0.1:8791/"
 exit /b
)
if exist "..\.venv-ajan1\Scripts\python.exe" (
 "..\.venv-ajan1\Scripts\python.exe" -B server.py
) else if exist "..\canli-demo\.venv\Scripts\python.exe" (
 "..\canli-demo\.venv\Scripts\python.exe" -B server.py
) else (
 python -B server.py
)
if errorlevel 1 pause

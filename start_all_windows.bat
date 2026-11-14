@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
 echo Python launcher not found. Please install Python 3.11 or 3.12.
 pause
 exit /b 1
)
start "GoldAnalysis MT5 Bridge" "%~dp0start_bridge_windows.bat"
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:8000/"
echo Starting GoldAnalysis browser app at http://127.0.0.1:8000/
echo Keep this window open to host the site locally. Ctrl+C to stop.
py -3 -m http.server 8000 --bind 127.0.0.1
pause

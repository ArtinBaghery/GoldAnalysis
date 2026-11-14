@echo off
chcp 65001 >nul
cd /d "%~dp0"
setlocal
if not defined GA_MT5_SYMBOL set GA_MT5_SYMBOL=XAUUSD
where py >nul 2>&1
if errorlevel 1 (
 echo Python launcher not found. Install Python 3.11 or 3.12 and add it to PATH.
 pause
 exit /b 1
)
py -3 -c "import MetaTrader5" >nul 2>&1
if errorlevel 1 (
 echo Installing MetaTrader5 free Python package...
 py -3 -m pip install MetaTrader5
 if errorlevel 1 (echo Failed to install MT5 package. & pause & exit /b 1)
)
echo.
echo Open MetaTrader 5 on Windows and log in to your own demo/live market feed.
echo This bridge ONLY READS OHLC candles; it cannot place orders.
echo Broker symbol: %GA_MT5_SYMBOL%
echo.
py -3 mt5_bridge.py
pause

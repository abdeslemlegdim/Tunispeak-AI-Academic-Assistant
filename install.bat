@echo off
REM TuniSpeak Installation Script

echo ============================================
echo    TuniSpeak - Installation
echo ============================================
echo.

echo [1/4] Creating virtual environment...
py -m venv venv

echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/4] Upgrading pip...
py -m pip install --upgrade pip

echo [4/4] Installing dependencies...
pip install -r requirements.txt

echo.
echo ============================================
echo    Installation Complete!
echo ============================================
echo.
echo Next steps:
echo   1. Copy .env.example to .env and configure
echo   2. Run: start_server.bat
echo   3. Open: http://localhost:8000
echo.
pause

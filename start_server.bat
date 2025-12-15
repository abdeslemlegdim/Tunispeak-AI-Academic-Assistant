@echo off
REM TuniSpeak Startup Script

echo ============================================
echo    TuniSpeak - Starting Server
echo ============================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo [1/3] Creating virtual environment...
    py -m venv venv
) else (
    echo [1/3] Virtual environment found
)

echo [2/3] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/3] Starting FastAPI server...
echo.
echo Server will be available at: http://localhost:8000
echo Press Ctrl+C to stop the server
echo.

set PYTHONPATH=%CD%
set TRANSFORMERS_NO_TENSORFLOW=1
py -m uvicorn src.api.main:app --reload --port 8000 --host 0.0.0.0

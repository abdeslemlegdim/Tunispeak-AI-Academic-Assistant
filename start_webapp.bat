@echo off
REM TuniSpeak - Application Web Complète

echo ============================================
echo    TuniSpeak - Démarrage Application
echo ============================================
echo.

echo [1/3] Initialisation base de données...
call venv\Scripts\activate.bat
python scripts\init_database.py

echo.
echo [2/3] Démarrage serveur...
echo.
echo Application disponible sur: http://localhost:8000
echo.
echo Pages disponibles:
echo   - Landing: http://localhost:8000
echo   - Login: http://localhost:8000/login  
echo   - Register: http://localhost:8000/register
echo   - Pricing: http://localhost:8000/pricing
echo   - Chat: http://localhost:8000/chat (après login)
echo.
echo [3/3] Lancement...

python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

pause

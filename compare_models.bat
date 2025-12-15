@echo off
REM Script pour comparer différents modèles

echo ============================================
echo    TuniSpeak - Comparaison de Modèles
echo ============================================
echo.

REM Activer l'environnement virtuel
call venv\Scripts\activate.bat

REM Lancer le script de comparaison
python scripts\compare_models.py %*

pause

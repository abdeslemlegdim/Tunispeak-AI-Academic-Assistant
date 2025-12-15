@echo off
REM Script pour tester un modèle spécifique
REM Usage: test_model.bat <modèle> <question>
REM Exemple: test_model.bat gpt-3.5-turbo "Comment s'inscrire?"

echo ============================================
echo    TuniSpeak - Test d'un Modèle
echo ============================================
echo.

if "%~1"=="" (
    echo Usage: test_model.bat ^<modèle^> ^<question^>
    echo.
    echo Modèles disponibles:
    echo   - gpt-3.5-turbo
    echo   - gpt-4
    echo   - gpt-4-turbo
    echo   - gpt-4o
    echo   - gpt-4o-mini
    echo.
    echo Exemple:
    echo   test_model.bat gpt-3.5-turbo "Comment s'inscrire à ESPRIT?"
    echo.
    pause
    exit /b 1
)

REM Activer l'environnement virtuel
call venv\Scripts\activate.bat

REM Lancer le script de test
python scripts\test_single_model.py %*

pause

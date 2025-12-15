@echo off
REM Script interactif pour choisir et tester un modèle

:menu
cls
echo ============================================
echo    TuniSpeak - Sélection de Modèle
echo ============================================
echo.
echo Choisissez un modèle à tester:
echo.
echo   1. GPT-3.5-Turbo    (Rapide et économique)
echo   2. GPT-4            (Intelligence maximale)
echo   3. GPT-4-Turbo      (Équilibré)
echo   4. GPT-4o           (Dernière version)
echo   5. GPT-4o-Mini      (Bon compromis)
echo.
echo   0. Quitter
echo.
set /p choice="Votre choix (0-5): "

if "%choice%"=="0" goto end
if "%choice%"=="1" set MODEL=gpt-3.5-turbo
if "%choice%"=="2" set MODEL=gpt-4
if "%choice%"=="3" set MODEL=gpt-4-turbo
if "%choice%"=="4" set MODEL=gpt-4o
if "%choice%"=="5" set MODEL=gpt-4o-mini

if not defined MODEL (
    echo.
    echo Choix invalide!
    timeout /t 2 >nul
    goto menu
)

echo.
echo Modèle sélectionné: %MODEL%
echo.
set /p question="Entrez votre question: "

if "%question%"=="" (
    echo.
    echo Aucune question fournie!
    timeout /t 2 >nul
    goto menu
)

echo.
echo ============================================
echo.

call venv\Scripts\activate.bat
python scripts\test_single_model.py %MODEL% "%question%"

echo.
echo ============================================
echo.
set /p continue="Tester un autre modèle? (O/N): "

if /i "%continue%"=="O" goto menu
if /i "%continue%"=="Y" goto menu

:end
echo.
echo Au revoir!
timeout /t 2 >nul

@echo off
REM Index documents script

echo ============================================
echo    TuniSpeak - Indexing Documents
echo ============================================
echo.

call venv\Scripts\activate.bat

py scripts\index_documents.py --input data\documents --output data\index

echo.
echo Indexing complete!
pause

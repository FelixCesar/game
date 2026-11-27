@echo off
cd /d "%~dp0"
"%~dp0.venv\Scripts\python.exe" "%~dp0main.py"
if errorlevel 1 (
    echo.
    echo El juego no pudo iniciarse. Comparte el error que aparece arriba.
    pause
)

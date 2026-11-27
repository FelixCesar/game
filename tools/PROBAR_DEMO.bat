@echo off
setlocal
if not exist "%~dp0NULL.exe" (
    echo Este lanzador debe estar junto a NULL.exe y su carpeta _internal.
    pause
    exit /b 1
)
set "NULL_SAVE_DIR=%APPDATA%\NULL\perfil_pruebas"
"%~dp0NULL.exe"
if errorlevel 1 (
    echo No se pudo iniciar la prueba. Conserva el error para revisarlo.
    pause
    exit /b 1
)
endlocal
exit /b 0

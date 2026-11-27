@echo off
setlocal
if not exist "%~dp0NULL.exe" (
    echo Conserva este lanzador junto a NULL.exe y _internal.
    pause
    exit /b 1
)
set "NULL_SAVE_DIR=%APPDATA%\NULL\revision_umbral_virus_v1"
if not exist "%NULL_SAVE_DIR%" mkdir "%NULL_SAVE_DIR%"
if not exist "%NULL_SAVE_DIR%\save.json" (
    > "%NULL_SAVE_DIR%\save.json" echo {"level":"root","character":"hombre","started":true,"glitches":["clip"],"flags":["youtube_done","whatsapp_done","desktop_intro"]}
    if errorlevel 1 exit /b 1
)
"%~dp0NULL.exe"
if errorlevel 1 exit /b 1
endlocal
exit /b 0

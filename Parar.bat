@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
if not exist ".venv\Scripts\python.exe" (
    echo Execute Instalar.bat primeiro.
    if not defined FLEETFLOW_NO_PAUSE pause
    exit /b 1
)
".venv\Scripts\python.exe" -m scripts.desktop stop
set "FLEETFLOW_STATUS=%ERRORLEVEL%"
if not defined FLEETFLOW_NO_PAUSE pause
exit /b %FLEETFLOW_STATUS%

@echo off
title Instalador de Zimu Stream
chcp 65001 >nul
setlocal
set "SCRIPT_DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%Instalar-Zimu-Stream.ps1"
echo.
pause
endlocal

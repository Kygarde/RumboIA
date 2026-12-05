@echo off
REM QA de humo contra la nube (iteraciones 2 y 5) a traves de Vercel
REM Log en logs\nube_qa.log. No muestra ningun secreto.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\nube.ps1" -Accion qa
pause

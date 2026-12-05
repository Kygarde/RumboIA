@echo off
REM Muestra el ultimo despliegue de cada servicio en Render
REM Log en logs\nube_estado.log. No muestra ningun secreto.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\nube.ps1" -Accion estado
pause

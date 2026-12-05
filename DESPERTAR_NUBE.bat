@echo off
REM Despierta los servicios de Render 2 minutos antes de la demo
REM Log en logs\nube_despertar.log. No muestra ningun secreto.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\nube.ps1" -Accion despertar
pause

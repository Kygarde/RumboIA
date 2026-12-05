@echo off
REM Diagnostico de la nube: repite llamadas por Vercel y directo al gateway, y lee errores de Render
REM Log en logs\nube_diagnostico.log. No muestra ningun secreto.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\nube.ps1" -Accion diagnostico
pause

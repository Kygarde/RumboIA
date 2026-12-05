@echo off
REM Paso 1 del despliegue: llaves y contrasenas de la nube, roles y esquemas en Neon, prueba de Upstash
REM Log en logs\nube_preparar.log. No muestra ningun secreto.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\nube.ps1" -Accion preparar
pause

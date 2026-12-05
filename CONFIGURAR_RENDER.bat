@echo off
REM Paso 3: carga los secretos en los 6 servicios de Render y los despliega (despues de crear el Blueprint)
REM Log en logs\nube_render.log. No muestra ningun secreto.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\nube.ps1" -Accion render
pause

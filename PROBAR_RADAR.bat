@echo off
REM Hace 1 busqueda real con Google Maps (Vertex) para comprobar la llave del radar
REM Log en logs\nube_probar_radar.log. No muestra ningun secreto.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\nube.ps1" -Accion probar_radar
pause

@echo off
REM Guarda la llave de la cuenta de servicio de GCP (radar con Google Maps) como variable de usuario
REM Log en logs\nube_llave_gcp.log. No muestra ningun secreto.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\nube.ps1" -Accion llave_gcp
pause

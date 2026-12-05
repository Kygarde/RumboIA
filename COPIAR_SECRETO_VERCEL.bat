@echo off
REM Copia al portapapeles el secreto que une Vercel con Render (RUMBO_SECRETO_BORDE). No lo muestra.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\nube.ps1" -Accion copiar_secreto
pause

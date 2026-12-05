@echo off
REM Doble clic SOLO después del VISTO BUENO de la Iteración 2: commit + push a la rama iteracion-2
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "iteracion-2" -Mensaje "feat(HU-001..004,HU-025): gateway, identidad, telemetria, web base, docker compose y CI"
pause

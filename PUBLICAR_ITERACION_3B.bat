@echo off
REM Doble clic SOLO despues del VISTO BUENO de la Iteracion 3B: commit + push a la rama iteracion-3b
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "iteracion-3b" -Mensaje "feat(HU-009..012): svc-inteligencia, analisis de competencia, posicionamiento y diagnostico 4P (pantallas 08, 10, 11, 12, 25)"
pause

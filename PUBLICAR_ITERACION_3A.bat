@echo off
REM Doble clic SOLO despues del VISTO BUENO de la Iteracion 3A: commit + push a la rama iteracion-3a
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "iteracion-3a" -Mensaje "feat(HU-005..008): svc-negocio y onboarding en 4 pasos (pantallas 04-07)"
pause

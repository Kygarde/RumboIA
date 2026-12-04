@echo off
REM Doble clic SOLO despues del VISTO BUENO de la Iteracion 3C: commit + push a la rama iteracion-3c
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "iteracion-3c" -Mensaje "feat(HU-013..016): plan estrategico, te parece este plan, inversion por capital y promociones (pantallas 13, 14, 15, 16)"
pause

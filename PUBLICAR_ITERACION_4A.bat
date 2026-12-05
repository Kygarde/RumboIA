@echo off
REM Doble clic SOLO despues del VISTO BUENO de la Iteracion 4A: commit + push a la rama iteracion-4a
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "iteracion-4a" -Mensaje "feat(HU-017..019): megaprompt de 8 secciones con historial y seguimiento de ventas contra la meta (pantallas 19 y 26)"
pause

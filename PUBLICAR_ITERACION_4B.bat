@echo off
REM Doble clic SOLO despues del VISTO BUENO de la Iteracion 4B: commit + push a la rama iteracion-4b
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "iteracion-4b" -Mensaje "feat(HU-020..024): marketplace de aliados con cotizaciones, comisiones, anuncios patrocinados y moderacion (pantallas 17, 18, 20, 21 y 22)"
pause

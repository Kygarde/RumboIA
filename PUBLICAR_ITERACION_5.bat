@echo off
REM Doble clic SOLO despues del VISTO BUENO de la Iteracion 5: commit + push a la rama iteracion-5
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "iteracion-5" -Mensaje "feat(HU-026, HU-027): estados de error con codigo, configuracion de perfil y negocio, regenerar plan y eliminar cuenta (pantallas 23 y 24)"
pause

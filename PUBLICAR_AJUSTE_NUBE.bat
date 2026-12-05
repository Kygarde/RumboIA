@echo off
REM Publica las correcciones de la nube (BUG-006 y BUG-007) en la rama iteracion-6
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "iteracion-6" -Mensaje "fix(nube): gateway sin respuestas comprimidas en Render y consumidor sin TimeoutError de Redis (BUG-006, BUG-007)"
pause

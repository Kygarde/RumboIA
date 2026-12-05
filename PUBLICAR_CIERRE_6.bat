@echo off
REM Publica el cierre de la Iteracion 6 (documentos con el VISTO BUENO) en la rama iteracion-6
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "iteracion-6" -Mensaje "docs(iteracion-6): VISTO BUENO del despliegue en la nube, ADR-025 aprobada y QA 15/15 y 10/10 en la nube"
pause

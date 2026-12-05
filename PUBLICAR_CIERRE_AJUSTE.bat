@echo off
REM Publica el cierre del ajuste de seguridad (etiquetas y documentos) en la rama ajuste-seguridad
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "ajuste-seguridad" -Mensaje "fix(web): Datos de demostracion solo en el Radar; Generado con IA en las demas pantallas. VISTO BUENO de ADR-026"
pause

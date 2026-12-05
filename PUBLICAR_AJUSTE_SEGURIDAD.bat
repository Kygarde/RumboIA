@echo off
REM Publica el ajuste de seguridad de la nube (ADR-026) en la rama ajuste-seguridad
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "ajuste-seguridad" -Mensaje "feat(seguridad): borde con secreto entre Vercel, gateway y servicios, limites de cuentas y analisis, y despertar desde el login (ADR-026)"
pause

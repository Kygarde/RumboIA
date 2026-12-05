@echo off
REM Doble clic despues de que INICIAR_RUMBO pase: la nube necesita el codigo en GitHub. Commit + push a iteracion-6
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "iteracion-6" -Mensaje "feat(despliegue): Render Free, Neon, Upstash y Vercel con consumidores en proceso (ADR-025)"
pause

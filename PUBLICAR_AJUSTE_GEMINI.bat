@echo off
REM Doble clic SOLO despues del VISTO BUENO del ajuste de proveedor de IA: commit + push a la rama ajuste-gemini
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\publicar.ps1" -Rama "ajuste-gemini" -Mensaje "feat(TT-06): svc-inteligencia usa la Gemini API (AI Studio, nivel gratuito); ADR-007, ADR-013 y ADR-014 revisadas"
pause

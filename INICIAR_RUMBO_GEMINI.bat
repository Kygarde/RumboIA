@echo off
REM Doble clic: levanta Rumbo con la IA real (Gemini API, nivel gratuito) y hace una prueba real.
REM Necesita la variable de entorno de usuario GEMINI_API_KEY (docs\guias\GEMINI_API.md). La key no se muestra.
REM Log en logs\iniciar_gemini.log y logs\prueba_gemini.log
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\iniciar.ps1" -Gemini
pause

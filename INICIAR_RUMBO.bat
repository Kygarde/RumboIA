@echo off
REM Doble clic: levanta Rumbo completo con Docker y corre el QA automático. Log en logs\iniciar.log
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\iniciar.ps1"
pause

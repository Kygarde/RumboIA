@echo off
REM Doble clic: detiene los contenedores de Rumbo (los datos se conservan)
cd /d "%~dp0"
docker compose -f infra/docker-compose.yml --env-file .env down
pause

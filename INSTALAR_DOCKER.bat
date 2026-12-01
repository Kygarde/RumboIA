@echo off
REM Instala Docker Desktop con winget (fuente oficial de Microsoft; paquete publicado por Docker Inc.)
REM Al ejecutarlo aceptas la licencia de Docker Desktop (gratis para uso educativo y personal).
echo Verificando winget...
winget --version >nul 2>&1
if errorlevel 1 (
  echo winget no esta disponible. Descarga Docker Desktop manualmente desde https://www.docker.com/products/docker-desktop/
  pause
  exit /b 1
)
echo Instalando Docker Desktop. Windows te pedira permiso de administrador: acepta.
winget install -e --id Docker.DockerDesktop --accept-package-agreements --accept-source-agreements
echo.
echo Si la instalacion termino bien:
echo   1. REINICIA la PC.
echo   2. Abre Docker Desktop una vez y espera a que diga "Engine running".
echo   3. Doble clic en INICIAR_RUMBO.bat
pause

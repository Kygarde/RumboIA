# Rumbo · Despliegue en la nube (Iteración 6). Lo lanzan PREPARAR_NUBE.bat, CONFIGURAR_RENDER.bat,
# ESTADO_NUBE.bat, DESPERTAR_NUBE.bat y QA_NUBE.bat. El trabajo lo hace scripts\nube.py.
# Los secretos solo se leen de variables de entorno de usuario: nunca se imprimen ni se escriben en archivos.
param([Parameter(Mandatory = $true)][ValidateSet("preparar", "render", "estado", "despertar", "qa", "diagnostico", "copiar_secreto", "llave_gcp", "probar_radar")][string]$Accion)
$ErrorActionPreference = "Continue"
$Raiz = (Resolve-Path "$PSScriptRoot\..\..").Path
Set-Location $Raiz
New-Item -ItemType Directory -Force -Path "$Raiz\logs" | Out-Null
Start-Transcript -Path "$Raiz\logs\nube_$Accion.log" -Force | Out-Null

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: no encuentro Python en el PATH." -ForegroundColor Red; Stop-Transcript | Out-Null; exit 1
}
if ($Accion -eq "preparar") {
    docker info *> $null
    if ($LASTEXITCODE -ne 0) {
        $exe = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
        if (Test-Path $exe) {
            Write-Host "Abriendo Docker Desktop (hasta 3 min)..."
            Start-Process $exe
            for ($i = 0; $i -lt 36; $i++) { Start-Sleep 5; docker info *> $null; if ($LASTEXITCODE -eq 0) { break } }
        }
    }
    cmd /c "python -c ""import cryptography"" >nul 2>&1"
    if ($LASTEXITCODE -ne 0) { python -m pip install --quiet cryptography }
}
if ($Accion -eq "probar_radar") {
    cmd /c "python -c ""import jwt, pydantic, cryptography"" >nul 2>&1"
    if ($LASTEXITCODE -ne 0) { python -m pip install --quiet "pyjwt[crypto]" pydantic }
}
python "$Raiz\scripts\nube.py" $Accion
$codigo = $LASTEXITCODE
Stop-Transcript | Out-Null
exit $codigo

# Rumbo · Arranque local completo (Windows). Lo lanza INICIAR_RUMBO.bat.
# Deja todo el detalle en logs\iniciar.log para revisar errores.
$ErrorActionPreference = "Continue"
$Raiz = (Resolve-Path "$PSScriptRoot\..\..").Path
Set-Location $Raiz
New-Item -ItemType Directory -Force -Path "$Raiz\logs" | Out-Null
Start-Transcript -Path "$Raiz\logs\iniciar.log" -Force | Out-Null

function Paso($t) { Write-Host "`n==> $t" -ForegroundColor Cyan }
function Falla($t) { Write-Host "ERROR: $t" -ForegroundColor Red; Stop-Transcript | Out-Null; exit 1 }

Paso "1/6 Verificando Docker"
docker info *> $null
if ($LASTEXITCODE -ne 0) {
    $exe = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (-not (Test-Path $exe)) { Falla "No encuentro Docker Desktop. Instálalo desde https://www.docker.com/products/docker-desktop/" }
    Write-Host "Abriendo Docker Desktop y esperando a que arranque (hasta 3 min)..."
    Start-Process $exe
    $ok = $false
    for ($i = 0; $i -lt 36; $i++) { Start-Sleep 5; docker info *> $null; if ($LASTEXITCODE -eq 0) { $ok = $true; break } }
    if (-not $ok) { Falla "Docker no respondió en 3 minutos. Ábrelo manualmente y vuelve a ejecutar." }
}
docker --version

Paso "2/6 Verificando Python"
$py = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $py) { Falla "No encuentro Python en el PATH (se necesita solo para generar las llaves y correr el QA)." }
python --version

Paso "3/6 Preparando .env (llaves JWT y contraseñas)"
if (-not (Test-Path "$Raiz\.env")) { Copy-Item "$Raiz\.env.example" "$Raiz\.env"; Write-Host ".env creado desde .env.example" }
python -c "import cryptography" 2>$null
if ($LASTEXITCODE -ne 0) { python -m pip install --quiet cryptography }
python "$Raiz\scripts\generar_llaves_jwt.py"

Paso "4/6 Colocando el CI de GitHub"
$ci = "$Raiz\.github\workflows\ci.yml"
$nuevo = (Test-Path "$PSScriptRoot\ci.yml") -and ((-not (Test-Path $ci)) -or ((Get-FileHash $ci).Hash -ne (Get-FileHash "$PSScriptRoot\ci.yml").Hash))
if ($nuevo) {
    New-Item -ItemType Directory -Force -Path (Split-Path $ci) | Out-Null
    Copy-Item "$PSScriptRoot\ci.yml" $ci
    Write-Host "ci.yml actualizado en .github\workflows"
} else { Write-Host "ci.yml ya estaba en su lugar" }

Paso "5/6 Construyendo y levantando los contenedores (la primera vez tarda varios minutos)"
docker compose -f infra/docker-compose.yml --env-file .env up --build -d 2>&1 | Tee-Object -FilePath "$Raiz\logs\docker_build.log"
if ($LASTEXITCODE -ne 0) { docker compose -f infra/docker-compose.yml --env-file .env logs --tail 80 *> "$Raiz\logs\docker_logs.log"; Falla "Falló docker compose. Revisa logs\docker_build.log y logs\docker_logs.log" }

Write-Host "Esperando a que el gateway y la web respondan (hasta 4 min)..."
$listo = $false
for ($i = 0; $i -lt 48; $i++) {
    Start-Sleep 5
    try {
        $g = Invoke-WebRequest -UseBasicParsing -TimeoutSec 4 http://localhost:8000/health
        $n = Invoke-WebRequest -UseBasicParsing -TimeoutSec 4 http://localhost:8002/health
        $ia = Invoke-WebRequest -UseBasicParsing -TimeoutSec 4 http://localhost:8003/health
        $w = Invoke-WebRequest -UseBasicParsing -TimeoutSec 4 http://localhost:3000/login
        if ($g.StatusCode -eq 200 -and $n.StatusCode -eq 200 -and $ia.StatusCode -eq 200 -and $w.StatusCode -eq 200) { $listo = $true; break }
    } catch { }
}
docker compose -f infra/docker-compose.yml --env-file .env ps
docker compose -f infra/docker-compose.yml --env-file .env logs --tail 60 *> "$Raiz\logs\docker_logs.log"
if (-not $listo) { Falla "Los servicios no respondieron a tiempo. Revisa logs\docker_logs.log" }

Paso "6/6 QA automático (regresión 2, 3A, 3B y 3C + Iteración 4A)"
Start-Sleep 5
$env:PYTHONIOENCODING = "utf-8"
python "$Raiz\scripts\qa_iteracion_2.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_2.log"
python "$Raiz\scripts\qa_iteracion_3a.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_3a.log"
python "$Raiz\scripts\qa_iteracion_3b.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_3b.log"
python "$Raiz\scripts\qa_iteracion_3c.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_3c.log"
python "$Raiz\scripts\qa_iteracion_4a.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_4a.log"

Write-Host "`nLISTO. Abre http://localhost:3000 (Claude te lo abre en su navegador)." -ForegroundColor Green
Stop-Transcript | Out-Null

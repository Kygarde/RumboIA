# Rumbo · Arranque local completo (Windows). Lo lanza INICIAR_RUMBO.bat (IA fake + QA completo)
# o INICIAR_RUMBO_GEMINI.bat (-Gemini: IA real con la Gemini API + prueba real).
# Deja todo el detalle en logs\iniciar.log (o logs\iniciar_gemini.log) para revisar errores.
# La API key NUNCA se imprime: se lee de la variable de usuario y solo vive en el entorno de este proceso.
param([switch]$Gemini)
$ErrorActionPreference = "Continue"
$Raiz = (Resolve-Path "$PSScriptRoot\..\..").Path
Set-Location $Raiz
New-Item -ItemType Directory -Force -Path "$Raiz\logs" | Out-Null
$LogInicio = if ($Gemini) { "$Raiz\logs\iniciar_gemini.log" } else { "$Raiz\logs\iniciar.log" }
Start-Transcript -Path $LogInicio -Force | Out-Null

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

if ($Gemini) {
    $clave = [Environment]::GetEnvironmentVariable("GEMINI_API_KEY", "User")
    if ([string]::IsNullOrWhiteSpace($clave)) { Falla "No encuentro la variable de usuario GEMINI_API_KEY. Sigue docs\guias\GEMINI_API.md" }
    $env:GEMINI_API_KEY = $clave.Trim()
    Remove-Variable clave
    $env:IA_PROVEEDOR = "gemini"
    Write-Host "Modo Gemini: la key pasa al contenedor por el entorno del proceso (no se muestra ni se guarda)."
} else {
    # Modo QA: la key no entra a ningún contenedor
    Remove-Item Env:GEMINI_API_KEY -ErrorAction SilentlyContinue
    $env:IA_PROVEEDOR = "fake"
}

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

$env:PYTHONIOENCODING = "utf-8"
if ($Gemini) {
    # Solo el QA 2 (no llama a la IA). El QA 3A en adelante crea onboardings que gastarían cuota del nivel gratuito.
    Paso "6/6 Prueba real con la Gemini API (QA 2 + un análisis y un plan reales)"
    Start-Sleep 5
    python "$Raiz\scripts\qa_iteracion_2.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_2.log"
    python "$Raiz\scripts\prueba_gemini.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\prueba_gemini.log"
    Write-Host "`nÚltimas llamadas a la IA (modelo, tokens, duración y error, sin datos del negocio):"
    docker compose -f infra/docker-compose.yml --env-file .env exec -T postgres psql -U postgres -d rumbo -c "SELECT tipo, modelo, exito, tokens_in, tokens_out, duracion_ms, left(error, 140) AS error FROM inteligencia.llamadas_ia ORDER BY id DESC LIMIT 8;" 2>&1 | Tee-Object -FilePath "$Raiz\logs\prueba_gemini.log" -Append
    Write-Host "`nLISTO (modo Gemini). Abre http://localhost:3000. Para volver al modo QA, usa INICIAR_RUMBO.bat." -ForegroundColor Green
    Stop-Transcript | Out-Null
    exit 0
}

Paso "6/6 QA automático (regresión 2, 3A, 3B, 3C, 4A y 4B + Iteración 5)"
Start-Sleep 5
python "$Raiz\scripts\qa_iteracion_2.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_2.log"
python "$Raiz\scripts\qa_iteracion_3a.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_3a.log"
python "$Raiz\scripts\qa_iteracion_3b.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_3b.log"
python "$Raiz\scripts\qa_iteracion_3c.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_3c.log"
python "$Raiz\scripts\qa_iteracion_4a.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_4a.log"
python "$Raiz\scripts\qa_iteracion_4b.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_4b.log"
python "$Raiz\scripts\qa_iteracion_5.py" 2>&1 | Tee-Object -FilePath "$Raiz\logs\qa_iteracion_5.log"

Write-Host "`nLISTO. Abre http://localhost:3000 (Claude te lo abre en su navegador)." -ForegroundColor Green
Stop-Transcript | Out-Null

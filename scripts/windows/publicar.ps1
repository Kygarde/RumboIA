# Rumbo · Publica la iteración aprobada en GitHub (lo lanza PUBLICAR_ITERACION.bat).
# Solo se ejecuta DESPUÉS del VISTO BUENO del PO. Nunca hace merge ni push a main.
param([Parameter(Mandatory = $true)][string]$Rama, [Parameter(Mandatory = $true)][string]$Mensaje)
$ErrorActionPreference = "Continue"
$Raiz = (Resolve-Path "$PSScriptRoot\..\..").Path
Set-Location $Raiz
New-Item -ItemType Directory -Force -Path "$Raiz\logs" | Out-Null
Start-Transcript -Path "$Raiz\logs\publicar.log" -Force | Out-Null

if ($Rama -in @("main", "master")) { Write-Host "No se publica directo en $Rama." -ForegroundColor Red; Stop-Transcript | Out-Null; exit 1 }
git remote -v
if (-not (git remote)) { Write-Host "No hay remoto 'origin'. Crea el repo en GitHub y ejecuta: git remote add origin <url>" -ForegroundColor Red; Stop-Transcript | Out-Null; exit 1 }

$actual = git rev-parse --abbrev-ref HEAD
if ($actual -ne $Rama) { git checkout -B $Rama }
# Saca del índice carpetas ajenas al proyecto que se hayan subido antes
if (git ls-files "Claude outputs") { git rm -r -q --cached "Claude outputs" }
git add -A
# Seguridad: nunca subir secretos
$prohibidos = git diff --cached --name-only | Select-String -Pattern '(^|/)\.env$|\.pem$|-gcp\.json$|(^|/)logs/'
if ($prohibidos) { git reset -q; Write-Host "Se detectaron archivos sensibles en el commit: $prohibidos. Cancelado." -ForegroundColor Red; Stop-Transcript | Out-Null; exit 1 }
# Seguridad: ninguna API key de Google en el contenido (patrón AIza...). Solo se informa el archivo, nunca la línea.
$conKey = git diff --cached -U0 | Select-String -Pattern 'AIza[0-9A-Za-z_\-]{35}' -List
if ($conKey) {
    $archivos = git grep --cached -l -E 'AIza[0-9A-Za-z_-]{35}'
    git reset -q; Write-Host "Se detectó una API key de Google en: $archivos. Bórrala del archivo. Cancelado." -ForegroundColor Red; Stop-Transcript | Out-Null; exit 1
}
git status --short
git commit -m $Mensaje -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01MfwsovTj4mWFabBhQkwzc8"
git push -u origin $Rama
if ($LASTEXITCODE -eq 0) { Write-Host "`nPublicado en la rama $Rama." -ForegroundColor Green } else { Write-Host "`nEl push falló. Si pidió credenciales, inicia sesión en la ventana de GitHub y vuelve a ejecutar." -ForegroundColor Red }
git log --oneline -3
Stop-Transcript | Out-Null

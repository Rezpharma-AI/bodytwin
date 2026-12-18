# activate_lab.ps1: activate the body-twin lab environment.
# Usage (dot-source so the environment stays active):  . .\activate_lab.ps1

$ErrorActionPreference = "Stop"
$Lab = "D:\bodytwin"
$Repo = Join-Path $Lab "body-twin"

# Session-level settings (also persisted as user variables earlier)
$env:GRADLE_USER_HOME = Join-Path $Lab "gradle_home"
$env:PIP_CACHE_DIR    = Join-Path $Lab "pip_cache"

Set-Location $Repo

$Activate = Join-Path $Repo ".venv\Scripts\Activate.ps1"
if (-not (Test-Path $Activate)) {
    throw "Virtual environment missing at $Activate. Recreate with: py -3 -m venv .venv"
}
. $Activate

Write-Host ""
Write-Host "== Lab environment ==" -ForegroundColor Cyan
Write-Host ("Repo:      " + (Get-Location))
Write-Host ("Python:    " + (python --version))
Write-Host ("pandas:    " + (python -c "import pandas; print(pandas.__version__)"))
Write-Host ("sklearn:   " + (python -c "import sklearn; print(sklearn.__version__)"))

$java = Get-Command java -ErrorAction SilentlyContinue
$javaLine = (cmd /c "java -version 2>&1" | Select-Object -First 1)
Write-Host ("Java:      " + $(if ($javaLine) { $javaLine } else { "not found" }))

$bundles = (Get-ChildItem "data\bronze\fhir\*.json" -ErrorAction SilentlyContinue).Count
$silver  = Test-Path "data\silver\observations.parquet"
Write-Host ("Bronze:    $bundles patient bundles")
Write-Host ("Silver:    " + $(if ($silver) { "observations.parquet present" } else { "MISSING, run src\parse_fhir.py" }))

$git = git -C $Repo rev-parse --abbrev-ref HEAD 2>$null
$dirty = (git -C $Repo status --short 2>$null | Measure-Object).Count
Write-Host ("Git:       branch $git, $dirty uncommitted change(s)")
Write-Host ""
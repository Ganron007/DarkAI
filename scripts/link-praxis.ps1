# Link Praxis from in-tree tools/praxis (parent-tracked) into global npm.
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path $PSScriptRoot -Parent
$PraxisDir = Join-Path $RepoRoot "tools\praxis"
if (-not (Test-Path $PraxisDir)) {
    throw "Praxis not found at: $PraxisDir"
}
if (-not (Test-Path (Join-Path $PraxisDir "package.json"))) {
    throw "Not a Praxis repo (no package.json): $PraxisDir"
}
Write-Host "Linking Praxis from: $PraxisDir"
Push-Location $PraxisDir
try {
    npm install
    npm link
} finally {
    Pop-Location
}
Write-Host "Done. Verify: praxis --help"

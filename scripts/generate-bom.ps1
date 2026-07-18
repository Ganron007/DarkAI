# Generate Agent Bill of Materials (ABOM) via Praxis.
# Outputs CycloneDX JSON to artifacts/abom.json (gitignored — generated artifact).
#
# Usage:
#   .\scripts\generate-bom.ps1
#
# Requires darkai-ops container running (lab-up.ps1 -TargetPhase core or higher).
param()
$ErrorActionPreference = "Stop"

$outPath = "/workspace/artifacts/abom.json"
Write-Host "Generating Agent Bill of Materials (CycloneDX)..."
docker exec darkai-ops praxis abom /workspace -o $outPath
if ($LASTEXITCODE -eq 0) {
    $hostPath = Join-Path $PSScriptRoot "..\artifacts\abom.json"
    Write-Host "ABOM written to $hostPath"
    Write-Host "Review it to audit all agents, tools, model access points, and dependencies."
} else {
    Write-Host "praxis abom failed — is darkai-ops running? (.\scripts\lab-up.ps1 -TargetPhase core)"
    exit 1
}

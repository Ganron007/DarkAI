# Start DarkAI Triage forensic UI
$ErrorActionPreference = "Stop"
$tri = Join-Path (Split-Path -Parent $PSScriptRoot) "tools\darkai-triage"
Set-Location $tri
if (-not (Test-Path "node_modules")) {
    npm install
}
npm run dev

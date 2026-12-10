# Start DarkAI Triage forensic UI
$ErrorActionPreference = "Stop"
$tri = Join-Path (Split-Path -Parent $PSScriptRoot) "tools\darkai-triage"
# BUG-12: Push/Pop-Location so the caller's working directory is restored
# (plain Set-Location leaked into the user's PowerShell session).
Push-Location $tri
try {
    if (-not (Test-Path "node_modules")) {
        npm install
    }
    npm run dev
}
finally {
    Pop-Location
}

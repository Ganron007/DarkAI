# Link Praxis from in-tree tools/praxis (parent-tracked) into global npm.
# Also symlinks tools/praxis-plugins/ → .praxis/agents/ so the Praxis
# plugin-loader (which scans [cwd]/.praxis/agents/) discovers custom DarkAI agents.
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

# Plugin symlink: .praxis/agents → tools/praxis-plugins
$PluginsDir = Join-Path $RepoRoot "tools\praxis-plugins"
$AgentsLink = Join-Path $RepoRoot ".praxis\agents"
if (Test-Path $PluginsDir) {
    if (-not (Test-Path (Join-Path $RepoRoot ".praxis"))) {
        New-Item -ItemType Directory -Path (Join-Path $RepoRoot ".praxis") -Force | Out-Null
    }
    if (-not (Test-Path $AgentsLink)) {
        # On Windows, create a junction (works without admin); on Unix, a symlink.
        if ($PSVersionTable.Platform -eq "Unix") {
            New-Item -ItemType SymbolicLink -Path $AgentsLink -Target $PluginsDir
        } else {
            cmd /c mklink /J "$AgentsLink" "$PluginsDir" 2>$null
        }
        Write-Host "Linked .praxis/agents → tools/praxis-plugins"
    }
} else {
    Write-Host "No tools/praxis-plugins/ found — skipping agent symlink"
}

Write-Host "Done. Verify: praxis --help"

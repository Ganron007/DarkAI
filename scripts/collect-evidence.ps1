# Collect local AI forensics evidence into one folder (read-only copy).
param(
    [string]$OutDir = ""
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$dest = if ($OutDir) { $OutDir } else { Join-Path $Root "artifacts\forensics-samples\collect-$stamp" }
New-Item -ItemType Directory -Force -Path $dest | Out-Null

$audit = Join-Path $Root "artifacts\logs\prompt-audit.jsonl"
if (Test-Path $audit) { Copy-Item $audit $dest }

$synthetic = Join-Path $Root "artifacts\forensics-samples\synthetic-attack-audit.jsonl"
if (Test-Path $synthetic) { Copy-Item $synthetic $dest }

$claudeRoot = Join-Path $env:USERPROFILE ".claude\projects"
if (Test-Path $claudeRoot) {
    Get-ChildItem -Path $claudeRoot -Recurse -Filter "*.jsonl" -ErrorAction SilentlyContinue |
        Select-Object -First 5 |
        ForEach-Object { Copy-Item $_.FullName $dest }
}

$codexRoot = Join-Path $env:USERPROFILE ".codex\sessions"
if (Test-Path $codexRoot) {
    Get-ChildItem -Path $codexRoot -Recurse -Filter "*rollout*.jsonl" -ErrorAction SilentlyContinue |
        Select-Object -First 3 |
        ForEach-Object { Copy-Item $_.FullName $dest }
}

@"
collection_time: $stamp
sources: audit, synthetic, claude (max 5), codex (max 3)
"@ | Set-Content (Join-Path $dest "MANIFEST.txt")

Write-Host "Collected to $dest"
Write-Host "Drop this folder's JSONL files into darkai-triage (http://localhost:5173)"

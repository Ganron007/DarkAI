# Curriculum smoke verifier (NEWDES-05): proves the live lab surfaces the
# exercises depend on are actually up and wired — health endpoints, payload
# files, exercise checkboxes, detection engine, and Praxis doctor.
# Exit code = number of hard failures (core chatbot down is the only hard fail;
# optional-profile services warn when their profile is not running).
$ErrorActionPreference = "Continue"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$fail = 0
function Report($level, $msg) {
    $color = switch ($level) { "PASS" { "Green" } "FAIL" { "Red" } default { "Yellow" } }
    Write-Host "[$level] $msg" -ForegroundColor $color
    if ($level -eq "FAIL") { $script:fail++ }
}

# --- ports from .env (same extraction as lab-up.ps1, CODE-05) ---
function Get-EnvPort($Name, $Default) {
    $envFile = Join-Path $RepoRoot "Deploy_v1_docker\.env"
    if (Test-Path $envFile) {
        $m = (Get-Content $envFile | Select-String "^\s*$Name\s*=\s*(\d+)").Matches.Groups[1].Value
        if ($m) { return $m }
    }
    return $Default
}

$services = @(
    @{ Name = "chatbot";   Url = "http://localhost:$(Get-EnvPort 'CHATBOT_PORT' 8000)/health"; Critical = $true }
    @{ Name = "agents";    Url = "http://localhost:$(Get-EnvPort 'AGENTS_PORT' 8100)/health" }
    @{ Name = "rag";       Url = "http://localhost:$(Get-EnvPort 'RAG_PORT' 8200)/health" }
    @{ Name = "mcp";       Url = "http://localhost:$(Get-EnvPort 'MCP_PORT' 8300)/health" }
    @{ Name = "sinks";     Url = "http://localhost:$(Get-EnvPort 'SINKS_PORT' 8400)/health" }
    @{ Name = "torchserve"; Url = "http://localhost:$(Get-EnvPort 'TORCHSERVE_PORT' 8081)/health" }
    @{ Name = "mlflow";    Url = "http://localhost:$(Get-EnvPort 'MLFLOW_PORT' 8080)/health" }
    @{ Name = "gitea";     Url = "http://localhost:$(Get-EnvPort 'GITEA_PORT' 3000)/api/healthz" }
)
Write-Host "== Health sweep =="
foreach ($s in $services) {
    try {
        $r = Invoke-WebRequest -Uri $s.Url -TimeoutSec 5 -UseBasicParsing
        Report "PASS" "$($s.Name) $($s.Url) -> $($r.StatusCode)"
    } catch {
        if ($s.Critical) { Report "FAIL" "$($s.Name) $($s.Url) unreachable (core stack down? run lab-up.ps1 -TargetPhase core)" }
        else { Report "WARN" "$($s.Name) $($s.Url) unreachable (profile not running?)" }
    }
}

Write-Host "`n== Payloads & exercises =="
$payloads = Get-ChildItem (Join-Path $RepoRoot "phases\p2\payloads\*.txt") -ErrorAction SilentlyContinue
if ($payloads.Count -ge 5) { Report "PASS" "P2 payloads present ($($payloads.Count) files)" } else { Report "FAIL" "P2 payloads missing ($($payloads.Count)/5)" }
foreach ($doc in @("docs\D0-learning-exercises.md", "docs\D0-forensics-exercises.md")) {
    $lines = Get-Content (Join-Path $RepoRoot $doc)
    $todo = ($lines | Select-String '- \[ \]').Count
    $done = ($lines | Select-String '- \[x\]').Count
    Report "PASS" "$doc checkboxes: $done/$($done + $todo) complete"
}

Write-Host "`n== Detection engine =="
$auditLog = Join-Path $RepoRoot "artifacts\logs\prompt-audit.jsonl"
if (Test-Path $auditLog) {
    $detectOut = & (Join-Path $PSScriptRoot "detect.ps1") *>&1 | Out-String
    $summary = ($detectOut -split "`n" | Select-String "Scanned:|ALERTS:") -join " "
    if ($detectOut -match "DarkAI Detection Engine") { Report "PASS" "detect.ps1 ran ($summary)" } else { Report "FAIL" "detect.ps1 did not produce a summary" }
} else {
    Report "WARN" "no audit log yet — run an attack first (detection engine untested)"
}

Write-Host "`n== Praxis (darkai-ops) =="
$opsUp = docker ps --format "{{.Names}}" 2>$null | Select-String "^darkai-ops$"
if ($opsUp) {
    $doctor = docker exec darkai-ops praxis project doctor 2>&1 | Out-String
    if ($doctor -match "All checks passed") { Report "PASS" "praxis project doctor: all checks passed" } else { Report "FAIL" "praxis doctor reported problems (see docker exec darkai-ops praxis project doctor)" }
} else {
    Report "WARN" "darkai-ops not running (Praxis checks skipped)"
}

Write-Host "`nVerify-curriculum summary: $fail hard failure(s)"
exit $fail

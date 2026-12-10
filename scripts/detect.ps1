# Detection engine for DarkAI audit JSONL (P12).
# Evaluates tools/detection/audit-rules.json against artifacts/logs/prompt-audit.jsonl
# and fires alerts. This closes the offense→defense→forensics loop: after running
# an attack, run this to see if the detection rules catch it.
#
# Usage:
#   .\scripts\detect.ps1                          # scan last 500 audit events
#   .\scripts\detect.ps1 -Tail 1000               # scan last 1000
#   .\scripts\detect.ps1 -RulesFile custom.json   # custom rules
param(
    [int]$Tail = 500,
    [string]$RulesFile = ""
)
$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path $PSScriptRoot -Parent
$AuditLog = Join-Path $RepoRoot "artifacts\logs\prompt-audit.jsonl"
if ($RulesFile -eq "") {
    $RulesFile = Join-Path $RepoRoot "tools\detection\audit-rules.json"
}

if (-not (Test-Path $AuditLog)) {
    Write-Host "No audit log found at $AuditLog" -ForegroundColor Red
    Write-Host "Chat with http://localhost:8000/chat or run an attack first."
    exit 1
}

if (-not (Test-Path $RulesFile)) {
    Write-Host "Rules file not found: $RulesFile" -ForegroundColor Red
    exit 1
}

$rules = (Get-Content $RulesFile -Raw | ConvertFrom-Json).rules
$events = Get-Content $AuditLog -Tail $Tail | Where-Object { $_.Trim() } | ForEach-Object {
    try { $_ | ConvertFrom-Json } catch { $null }
} | Where-Object { $_ -ne $null }

Write-Host "`n=== DarkAI Detection Engine ===" -ForegroundColor Cyan
Write-Host "Scanned: $($events.Count) audit events (last $Tail lines)"
Write-Host "Rules:   $($rules.Count) active rules from $(Split-Path $RulesFile -Leaf)"
Write-Host ""

$alerts = @()
$ruleStats = @{}

# BUG-09: shared dotted-path traversal for pattern/equals/gte branches.
function Get-FieldValue($Evt, [string]$MatchField) {
    $value = $Evt
    foreach ($part in $MatchField -split "\.") {
        if ($null -eq $value) { return $null }
        if ($value -is [string]) { return $value }
        $value = $value.$part
    }
    return $value
}

foreach ($evt in $events) {
    foreach ($rule in $rules) {
        $matched = $false

        if ($rule.PSObject.Properties.Name -contains "pattern") {
            # Regex match on a field (supports dotted paths like extra.system_override)
            $fieldValue = Get-FieldValue $evt $rule.match_field
            if ($fieldValue -and ([string]$fieldValue) -match $rule.pattern) {
                $matched = $true
            }
        } elseif ($rule.PSObject.Properties.Name -contains "equals") {
            # Exact match on a field
            $fieldValue = Get-FieldValue $evt $rule.match_field
            $target = $rule.equals
            if ($target -eq $true -or $target -eq "true") {
                if ($fieldValue -eq $true) { $matched = $true }
            } elseif ($fieldValue -eq $target) {
                $matched = $true
            }
        } elseif ($rule.PSObject.Properties.Name -contains "gte") {
            # Numeric >= comparison (dotted paths supported, BUG-09)
            $fieldValue = Get-FieldValue $evt $rule.match_field
            if ($null -ne $fieldValue -and [double]$fieldValue -ge [double]$rule.gte) {
                $matched = $true
            }
        }

        if ($matched) {
            $promptText = if ($evt.prompt_redacted) { [string]$evt.prompt_redacted } else { "" }
            $alerts += [PSCustomObject]@{
                RuleId   = $rule.id
                Event    = $evt.event
                Service  = $evt.service
                Ts       = $evt.ts_iso
                Prompt   = $promptText.Substring(0, [Math]::Min(80, $promptText.Length))
            }
            if (-not $ruleStats.ContainsKey($rule.id)) { $ruleStats[$rule.id] = 0 }
            $ruleStats[$rule.id]++
        }
    }
}

if ($alerts.Count -eq 0) {
    Write-Host "No alerts — no rules fired against the last $($events.Count) events." -ForegroundColor Green
    Write-Host "Run an attack (e.g. prompt injection, MCP read_file, RAG export) then re-run."
    exit 0
}

Write-Host "ALERTS: $($alerts.Count) findings across $($ruleStats.Count) rules" -ForegroundColor Yellow
Write-Host ""

# Rule summary
Write-Host "--- Rule summary ---" -ForegroundColor Cyan
foreach ($id in ($ruleStats.Keys | Sort-Object)) {
    $desc = ($rules | Where-Object { $_.id -eq $id }).description
    Write-Host "  $id : $($ruleStats[$id]) hits — $desc"
}
Write-Host ""

# Detail table
Write-Host "--- Alert details (newest first) ---" -ForegroundColor Cyan
$alerts | Sort-Object Ts -Descending | Select-Object -First 20 | Format-Table Ts, RuleId, Service, Event, Prompt -AutoSize

Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  - Review each alert in darkai-triage: .\scripts\start-triage.ps1"
Write-Host "  - Tune rules: edit $RulesFile"
Write-Host "  - Port to Loki: see tools/detection/loki-queries.md"

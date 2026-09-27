# Query prompt audit log (P12 / P13 helper)
# Schema v2 — see docs/telemetry-review-procedure.md
param(
    [string]$Service = "",
    [string]$Event = "",
    [string]$ToolName = "",
    [string]$PromptHash = "",
    [switch]$IsError,
    [int]$Tail = 50
)

$log = Join-Path $PSScriptRoot "..\artifacts\logs\prompt-audit.jsonl"
if (-not (Test-Path $log)) {
    Write-Host "No audit log yet. Chat with http://localhost:8000/chat first."
    exit 0
}

Get-Content $log -Tail 500 | ForEach-Object {
    if ($_.Trim()) {
        # A container may be mid-append, leaving a partial JSON line on the
        # tail — skip it instead of aborting the whole query.
        try { $_ | ConvertFrom-Json } catch { }
    }
} | Where-Object {
    ($Service -eq "" -or $_.service -eq $Service) -and
    ($Event -eq "" -or $_.event -eq $Event) -and
    ($ToolName -eq "" -or $_.tool_name -eq $ToolName) -and
    ($PromptHash -eq "" -or $_.prompt_hash -eq $PromptHash) -and
    (-not $IsError -or $_.is_error -eq $true)
} | Select-Object -Last $Tail | Format-Table ts_iso, service, event, tool_name, user_id, prompt_hash, is_error -AutoSize

# Exercise progress grader (FEAT-04): counts ticked checkboxes per phase in
# the exercises docs and deliverable files present under phases/pX/artifacts.
# This only READS your progress markers — tick boxes in the docs as you
# complete exercises (or let this script show you what's left).
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot

function Get-PhaseProgress($DocPath, $PrefixPattern) {
    $counts = @{}  # phase -> @{done; total}
    $currentPhase = $null
    foreach ($line in Get-Content (Join-Path $RepoRoot $DocPath)) {
        if ($line -match '^# (P\d+) —') { $currentPhase = $Matches[1] }
        # Only count actual checkbox lines (table rows / status lines) —
        # bold EX mentions in prose/walkthroughs must not double-count.
        if ($line -notmatch '^\|?\s*- \[[ xX]\]') { continue }
        $phase = $null
        if ($line -match $PrefixPattern) { $phase = $Matches[2] }
        elseif ($currentPhase) { $phase = $currentPhase }
        if (-not $phase) { continue }
        if (-not $counts.ContainsKey($phase)) { $counts[$phase] = @{ Done = 0; Total = 0 } }
        $counts[$phase].Total++
        if ($line -match '- \[x\]') { $counts[$phase].Done++ }
    }
    return $counts
}

$learning = Get-PhaseProgress "docs\D0-learning-exercises.md" '\*\*(EX-(P\d+)-\d+)'
$forensics = Get-PhaseProgress "docs\D0-forensics-exercises.md" '(EX-(F)-\d+)'
if ($forensics.ContainsKey("P13")) { $learning["P13"] = $forensics["P13"] }
elseif ($forensics.ContainsKey("F")) { $learning["P13"] = @{ Done = $forensics["F"].Done; Total = $forensics["F"].Total } }

$totalDone = 0; $totalAll = 0
$rows = foreach ($phase in ($learning.Keys | Sort-Object { [int]($_.Substring(1)) })) {
    $c = $learning[$phase]
    $totalDone += $c.Done; $totalAll += $c.Total
    $artDir = Join-Path $RepoRoot "phases\$($phase.ToLower())\artifacts"
    $artCount = 0
    if (Test-Path $artDir) {
        $artCount = (Get-ChildItem $artDir -File | Where-Object { $_.Name -ne ".gitkeep" }).Count
    }
    [PSCustomObject]@{
        Phase     = $phase
        Done      = $c.Done
        Total     = $c.Total
        Artifacts = $artCount
    }
}
$rows | Format-Table -AutoSize
Write-Host "Overall: $totalDone/$totalAll exercises ticked complete."
if ($totalAll -gt 0 -and $totalDone -eq 0) {
    Write-Host "No exercises ticked yet — start with P0 (docs/D0-learning-exercises.md) + ONBOARDING-FIRST-JAILBREAK.md."
}

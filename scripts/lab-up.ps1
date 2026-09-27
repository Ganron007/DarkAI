# DarkAI lab — bring up services by phase profile (Windows)

# Quick parse self-test (no Docker calls):
#   .\scripts\lab-up.ps1 --self-test

$allowedPhases = @("core", "p2", "p3", "p4", "p6", "p7", "p8", "ollama", "observability", "full")

function Resolve-TargetPhase {
    param(
        [string[]]$Argv,
        [string]$DefaultPhase
    )

    $target = $DefaultPhase
    if ($Argv.Count -ge 2 -and $Argv[0] -in @("-TargetPhase", "-Phase", "-p")) {
        $target = [string]$Argv[1]
    } elseif ($Argv.Count -ge 1 -and $Argv[0] -notmatch '^-') {
        $target = [string]$Argv[0]
    }
    return $target
}

if ($args -contains "--self-test") {
    $tests = @(
        @{ Name = "default"; Argv = @(); Expected = "core" },
        @{ Name = "positional"; Argv = @("p2"); Expected = "p2" },
        @{ Name = "-TargetPhase"; Argv = @("-TargetPhase", "p7"); Expected = "p7" },
        @{ Name = "-Phase"; Argv = @("-Phase", "p8"); Expected = "p8" },
        @{ Name = "-p"; Argv = @("-p", "ollama"); Expected = "ollama" }
    )

    $failed = 0
    foreach ($t in $tests) {
        $actual = Resolve-TargetPhase -Argv $t.Argv -DefaultPhase "core"
        if ($actual -ne $t.Expected) {
            Write-Host "FAIL $($t.Name): expected '$($t.Expected)' got '$actual'"
            $failed++
        } else {
            Write-Host "PASS $($t.Name): $actual"
        }
    }

    if ($failed -gt 0) {
        throw "Self-test failed ($failed)."
    }

    Write-Host "All parse self-tests passed."
    exit 0
}

$TargetPhase = Resolve-TargetPhase -Argv $args -DefaultPhase "core"

if ($allowedPhases -notcontains $TargetPhase) {
    throw "Invalid phase '$TargetPhase'. Allowed: $($allowedPhases -join ', ')"
}

$ErrorActionPreference = "Stop"
# Work from the compose directory, but always return the caller's CWD — phase
# docs tell learners to run .\scripts\detect.ps1 from the repo root right after.
$RepoRoot = Split-Path -Parent $PSScriptRoot
$ComposeDir = Join-Path $RepoRoot "Deploy_v1_docker"
Push-Location $ComposeDir
try {

if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
    Write-Host "Created .env from .env.example"
}

$phaseArgs = @()
$serviceArgs = @()

switch ($TargetPhase) {
    "core" {
        $serviceArgs = @("darkai-ops", "darkai-llm")
        if (Test-Path ".env") {
            $isOllama = Get-Content .env | Select-String -Pattern '^\s*LLM_BACKEND\s*=\s*ollama'
            if ($isOllama) {
                Write-Host "LLM_BACKEND=ollama detected in .env. Automatically adding ollama profile and darkai-ollama service."
                $phaseArgs = @("--profile", "ollama")
                $serviceArgs += "darkai-ollama"
            }
        }
    }
    "p2" { $phaseArgs = @("--profile", "p2plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-sinks") }
    "p3" { $phaseArgs = @("--profile", "p3plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-agents") }
    "p4" { $phaseArgs = @("--profile", "p4plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-rag") }
    "p6" { $phaseArgs = @("--profile", "p6plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-mcp") }
    "p7" { $phaseArgs = @("--profile", "p7plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-infra") }
    "p8" { $phaseArgs = @("--profile", "p8plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-torchserve", "darkai-mlflow") }
    "ollama" {
        $phaseArgs = @("--profile", "ollama")
        $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-ollama")
        (Get-Content .env) -replace '^LLM_BACKEND=.*', 'LLM_BACKEND=ollama' | Set-Content .env
    }
    "observability" {
        $phaseArgs = @("--profile", "observability")
        $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-loki", "darkai-promtail")
    }
    "full" {
        $phaseArgs = @("--profile", "p2plus", "--profile", "p3plus", "--profile", "p4plus", "--profile", "p6plus", "--profile", "p7plus", "--profile", "p8plus", "--profile", "ollama", "--profile", "observability")
        $serviceArgs = @()
    }
}

$cmd = @("compose", "-f", "docker-compose.darkai-v1.yml") + $phaseArgs + @("up", "-d", "--build") + $serviceArgs
Write-Host "docker $($cmd -join ' ')"

# docker writes progress/pull output to stderr; with ErrorActionPreference=Stop
# on Windows PowerShell 5.1 that aborts the script mid-bring-up. Run the native
# calls with Continue and gate on the real exit code instead.
$ErrorActionPreference = "Continue"
& docker @cmd
$composeExit = $LASTEXITCODE
& docker compose -f docker-compose.darkai-v1.yml ps
$ErrorActionPreference = "Stop"
if ($composeExit -ne 0) {
    throw "docker compose up failed (exit $composeExit). See the output above."
}
Write-Host "`nEndpoints:"
Write-Host "  Chatbot  http://localhost:8000/docs"
Write-Host "  Jupyter  docker exec -d darkai-ops bash /workspace/scripts/start-jupyter.sh"
Write-Host "           http://localhost:8888 (token in .env JUPYTER_TOKEN)"
}
finally {
    Pop-Location
}

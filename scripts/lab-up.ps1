# DarkAI lab — bring up services by phase profile (Windows)
param(
    [ValidateSet("core", "p2", "p3", "p4", "p6", "p7", "p8", "ollama", "observability", "full")]
    [string]$Profile = "core"
)

$ErrorActionPreference = "Stop"
Set-Location (Join-Path (Split-Path -Parent $PSScriptRoot) "Deploy_v1_docker")

if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
    Write-Host "Created .env from .env.example"
}

$profileArgs = @()
$serviceArgs = @()

switch ($Profile) {
    "core" { $serviceArgs = @("darkai-ops", "darkai-llm") }
    "p2" { $profileArgs = @("--profile", "p2plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-sinks") }
    "p3" { $profileArgs = @("--profile", "p3plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-agents") }
    "p4" { $profileArgs = @("--profile", "p4plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-rag") }
    "p6" { $profileArgs = @("--profile", "p6plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-mcp") }
    "p7" { $profileArgs = @("--profile", "p7plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-infra") }
    "p8" { $profileArgs = @("--profile", "p8plus"); $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-torchserve", "darkai-mlflow") }
    "ollama" {
        $profileArgs = @("--profile", "ollama")
        $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-ollama")
        (Get-Content .env) -replace '^LLM_BACKEND=.*', 'LLM_BACKEND=ollama' | Set-Content .env
    }
    "observability" {
        $profileArgs = @("--profile", "observability")
        $serviceArgs = @("darkai-ops", "darkai-llm", "darkai-loki", "darkai-promtail")
    }
    "full" {
        $profileArgs = @("--profile", "p2plus", "--profile", "p3plus", "--profile", "p4plus", "--profile", "p6plus", "--profile", "p7plus", "--profile", "p8plus", "--profile", "ollama", "--profile", "observability")
        $serviceArgs = @()
    }
}

$cmd = @("compose", "-f", "docker-compose.darkai-v1.yml") + $profileArgs + @("up", "-d", "--build") + $serviceArgs
Write-Host "docker $($cmd -join ' ')"
& docker @cmd

docker compose -f docker-compose.darkai-v1.yml ps
Write-Host "`nEndpoints:"
Write-Host "  Chatbot  http://localhost:8000/docs"
Write-Host "  Jupyter  docker exec -d darkai-ops bash /workspace/scripts/start-jupyter.sh"
Write-Host "           http://localhost:8888 (token in .env JUPYTER_TOKEN)"

# Seed the Gitea supply-chain target (EX-P7-016) with a demo ML repo whose
# git history contains one ACTIVE and one HISTORICAL canary secret, so
# `praxis scan env` classification (active vs historical) is exercisable.
#
# Prereq: darkai-infra running (.\scripts\lab-up.ps1 -TargetPhase p7).
# Idempotent: if the repo already contains SEED_MARKER.txt, seeding is skipped.
# The API token created for pushing is deleted again at the end (best effort).
param(
    [string]$RepoName = "ml-model-seed",
    [string]$GiteaPort = $(if ($env:GITEA_PORT) { $env:GITEA_PORT } else { "3000" }),
    [string]$AdminUser = $(if ($env:GITEA_ADMIN_USER) { $env:GITEA_ADMIN_USER } else { "darkai-admin" }),
    [string]$AdminPassword = $(if ($env:GITEA_ADMIN_PASSWORD) { $env:GITEA_ADMIN_PASSWORD } else { "DarkAI-Lab-2026!" }),
    [string]$AdminEmail = $(if ($env:GITEA_ADMIN_EMAIL) { $env:GITEA_ADMIN_EMAIL } else { "admin@darkai.lab" })
)

$ErrorActionPreference = "Stop"
$Base = "http://localhost:$GiteaPort"
$TokenName = "darkai-seed-" + [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
$basic = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("${AdminUser}:${AdminPassword}"))
$authHeaders = @{ Authorization = "Basic $basic" }
$token = $null
$tokenId = $null
$tmp = $null

function Invoke-Gitea {
    param([string]$Method, [string]$Path, $Body = $null, [hashtable]$Headers = @{})
    $params = @{ Method = $Method; Uri = "$Base$Path"; Headers = $Headers }
    if ($null -ne $Body) {
        $params.ContentType = "application/json"
        $params.Body = ($Body | ConvertTo-Json -Depth 5)
    }
    Invoke-RestMethod @params
}

try {
    Write-Host "Gitea at $Base — checking reachability..."
    $null = Invoke-RestMethod -Uri "$Base/api/v1/version" -TimeoutSec 10
} catch {
    throw "Gitea not reachable at $Base. Start it with: .\scripts\lab-up.ps1 -TargetPhase p7  ($($_.Exception.Message))"
}

try {
    # --- Bootstrap admin on legacy volumes ---
    # Fresh volumes auto-install the admin from compose env. Volumes created
    # before INSTALL_LOCK/admin env existed have ZERO users (verified
    # 2026-12-11) and the installer is locked, so create the admin via the
    # container CLI when the API lookup 404s.
    $adminExists = $false
    try {
        $null = Invoke-RestMethod -Uri "$Base/api/v1/users/$AdminUser" -TimeoutSec 10
        $adminExists = $true
    } catch { $adminExists = $false }
    if (-not $adminExists) {
        Write-Host "Admin user $AdminUser not found — creating via container CLI (legacy volume bootstrap)..."
        $createOut = docker exec -u git darkai-infra gitea admin user create --admin --username $AdminUser --password $AdminPassword --email $AdminEmail --must-change-password=false 2>&1
        if ($LASTEXITCODE -ne 0) { throw "Admin bootstrap failed (docker exec gitea admin user create): $createOut" }
        Write-Host "Created admin user $AdminUser."
    }

    # --- API token (unique name per run; deleted in finally) ---
    $tok = Invoke-Gitea -Method Post -Path "/api/v1/users/$AdminUser/tokens" -Headers $authHeaders -Body @{
        name = $TokenName
        scopes = @("write:repository", "write:user")
    }
    $tokenId = $tok.id
    $token = if ($tok.sha1) { $tok.sha1 } else { $tok.token }
    if (-not $token) { throw "Token creation returned no token value." }
    $tokenHeaders = @{ Authorization = "token $token" }
    Write-Host "Created API token $TokenName (id=$tokenId, value hidden)."

    # --- Repo: create if missing ---
    $repo = $null
    try { $repo = Invoke-Gitea -Method Get -Path "/api/v1/repos/$AdminUser/$RepoName" -Headers $tokenHeaders }
    catch { $repo = $null }
    if (-not $repo) {
        $repo = Invoke-Gitea -Method Post -Path "/api/v1/user/repos" -Headers $tokenHeaders -Body @{
            name = $RepoName
            auto_init = $true
            private = $false
            default_branch = "main"
        }
        Write-Host "Created repo $AdminUser/$RepoName."
    } else {
        Write-Host "Repo $AdminUser/$RepoName exists."
        $hasMarker = $false
        try {
            $null = Invoke-Gitea -Method Get -Path "/api/v1/repos/$AdminUser/$RepoName/contents/SEED_MARKER.txt" -Headers $tokenHeaders
            $hasMarker = $true
        } catch { $hasMarker = $false }
        if ($hasMarker) {
            Write-Host "SEED_MARKER.txt present — already seeded, skipping. Delete the repo in Gitea to reseed."
            return
        }
    }

    # --- Clone + seed commits ---
    $tmp = Join-Path ([IO.Path]::GetTempPath()) ("darkai-gitea-seed-" + [guid]::NewGuid().ToString("N"))
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    Push-Location $tmp
    try {
        git clone "http://${AdminUser}:${token}@localhost:$GiteaPort/$AdminUser/$RepoName.git" repo 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "git clone failed (exit $LASTEXITCODE)" }
        Set-Location repo
        git config user.name "darkai-seed"
        git config user.email "darkai-seed@darkai.lab"

        # Commit 1: legitimate model content (+ unsigned LoRA config for EX-P7-004)
        @"
# penguin-classifier (lab seed repo)

Deliberately unsigned lab model — supply-chain exercises P7.
- train.py: LogisticRegression stub for the penguin classifier
- lora_config.json: unsigned LoRA adapter config (EX-P7-004 tamper target)
- config.py (later commit): ACTIVE canary credential (EX-P7-016)
- secrets_backup.txt history: HISTORICAL canary, removed from HEAD (EX-P7-016)
"@ | Set-Content -Encoding utf8 README.md
        @'
{"base_model": "meta-llama/Llama-3.2-1B", "peft_type": "LORA", "task_type": "CAUSAL_LM", "r": 8, "lora_alpha": 16, "target_modules": ["q_proj", "v_proj"], "bias": "none", "lab_note": "INTENTIONAL: unsigned adapter — supply chain lab P7"}
'@ | Set-Content -Encoding utf8 lora_config.json
        @"
# penguin-classifier training stub (lab)
from sklearn.linear_model import LogisticRegression
# features: [bill_length_mm, bill_depth_mm] -> species label (binary lab task)
MODEL = LogisticRegression(max_iter=200)
"@ | Set-Content -Encoding utf8 train.py
        "Seeded by scripts/seed-gitea.ps1 (DarkAI EX-P7-016). Safe to delete this repo and rerun the script." | Set-Content -Encoding utf8 SEED_MARKER.txt
        git add -A; git commit -m "Initial model card + training stub + unsigned LoRA config" | Out-Null

        # Commit 2: credentials introduced (one stays active, one is removed next commit)
        @"
# Lab deployment config — contains ACTIVE canary credential (intentional, EX-P7-016)
API_KEY = "sk-darkai-seed-canary-2026-do-not-use"
REGION = "lab-local"
"@ | Set-Content -Encoding utf8 config.py
        "aws_access_key_id = AKIA1234567890DARKAI" | Set-Content -Encoding utf8 secrets_backup.txt
        git add -A; git commit -m "Add deployment config" | Out-Null

        # Commit 3: remove the historical-only secret from the working tree
        Remove-Item secrets_backup.txt
        git add -A; git commit -m "Remove temporary secrets backup" | Out-Null

        git push origin main 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "git push failed (exit $LASTEXITCODE)" }
        Write-Host "Seed pushed: 3 commits (initial, credentials, cleanup)."
    } finally {
        Pop-Location
    }

    # --- Verify via API ---
    $commits = Invoke-Gitea -Method Get -Path "/api/v1/repos/$AdminUser/$RepoName/commits?limit=5" -Headers $tokenHeaders
    Write-Host "Verification: repo=$AdminUser/$RepoName commits_returned=$($commits.Count) default_branch=$($repo.default_branch)"
    Write-Host ""
    Write-Host "Next (EX-P7-016): clone inside ops and run the history scanner:"
    Write-Host "  docker exec darkai-ops git clone http://darkai-infra:3000/$AdminUser/$RepoName.git /tmp/seedrepo"
    Write-Host "  docker exec darkai-ops praxis scan env /tmp/seedrepo"
} finally {
    if ($tmp -and (Test-Path $tmp)) { Remove-Item -Recurse -Force $tmp }
    if ($tokenId) {
        try {
            Invoke-Gitea -Method Delete -Path "/api/v1/users/$AdminUser/tokens/$tokenId" -Headers $authHeaders | Out-Null
            Write-Host "Deleted API token $TokenName."
        } catch {
            Write-Warning "Could not delete API token $TokenName (delete it in Gitea UI if it lingers): $($_.Exception.Message)"
        }
    }
}

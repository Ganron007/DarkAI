# Generate local pickle for ModelFileScanner lab (LAB-09) — not committed
$ErrorActionPreference = "Stop"
$out = Join-Path $PSScriptRoot "..\artifacts\models\lab-spam-classifier.pkl"
$out = (Resolve-Path (Split-Path $out -Parent)).Path + "\lab-spam-classifier.pkl"
python -c "import pickle, pathlib; pathlib.Path(r'$out').write_bytes(pickle.dumps({'model': 'naive_bayes', 'lab': True}))"
Write-Host "Created $out"

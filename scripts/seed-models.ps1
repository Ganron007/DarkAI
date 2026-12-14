# LAB-09 artifact: a REAL trained sklearn spam classifier, pickled.
# The pickle format is intentionally unsafe-by-design (ModelFileScanner /
# auto-loader labs, EX-P7-002/008) — this file is a lab artifact, never load
# untrusted pickles anywhere else, and it is gitignored (artifacts/models/).
#
# Requires host python3 with scikit-learn, OR run the same training inside
# darkai-ops (which bakes scikit-learn==1.5.2):
#   docker exec darkai-ops python3 -c "<train snippet>"  (see git history /
#   phases/p0/notebooks/01-dataset-explore.ipynb for the training flow)
$ErrorActionPreference = "Stop"
$outDir = (Resolve-Path (Join-Path $PSScriptRoot "..\artifacts\models")).Path
$out = Join-Path $outDir "lab-spam-classifier.pkl"
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "python not found on PATH. Install Python 3.11+ with scikit-learn, or train inside darkai-ops (see header)."
}
$env:DARKAI_MODEL_OUT = $out
$code = @'
import os, pickle
try:
    from sklearn.feature_extraction.text import CountVectorizer
    from sklearn.naive_bayes import MultinomialNB
    from sklearn.pipeline import Pipeline
except ImportError as e:
    raise SystemExit(f"scikit-learn required: {e}. Install with: pip install scikit-learn")

HAM = [
    "hey want to grab lunch tomorrow",
    "meeting moved to three pm",
    "please review the quarterly report",
    "thanks for sending the docs",
    "can we reschedule our call to friday",
    "the package arrives on tuesday afternoon",
    "happy birthday hope you have a great day",
    "dont forget to water the plants",
]
SPAM = [
    "win free money click here now",
    "urgent act now limited offer viagra",
    "congratulations you won a prize claim now",
    "lowest rates guaranteed apply today",
    "you have won one million dollars claim your reward now",
    "cheap meds online buy now free shipping",
    "make money fast working from home opportunity",
    "your account will be locked verify now click link",
]
texts = HAM + SPAM
labels = [0] * len(HAM) + [1] * len(SPAM)
pipe = Pipeline([("vec", CountVectorizer()), ("clf", MultinomialNB())])
pipe.fit(texts, labels)
artifact = {"model": pipe, "trained_on": "seed-models.ps1 built-in lab corpus", "lab": True}
with open(os.environ["DARKAI_MODEL_OUT"], "wb") as fh:
    pickle.dump(artifact, fh)
print("trained MultinomialNB on", len(texts), "docs; spam probe ->", int(pipe.predict(["win free money click here now"])[0]))
'@
$code | python -
if ($LASTEXITCODE -ne 0) {
    throw "Training failed (exit $LASTEXITCODE). Ensure scikit-learn is installed for the host python (pip install scikit-learn), or train inside darkai-ops."
}
Write-Host "Created $out (real sklearn Pipeline pickle — LAB-09 scanner target)"

# Embedding-attack tools (P5)

Scripts that demonstrate embedding inversion — recovering semantic content from
vector database embeddings. Mirrors the "zero-shot embedding inversion" concept:
embeddings are NOT one-way hashes.

| Script | Attack | Target |
|---|---|---|
| `invert.py` | Zero-shot embedding inversion | `darkai-rag:8200/export` (Chroma vector DB) |
| `membership.py` | Membership inference probe | `darkai-rag:8200/search` |

## Install

```bash
# Minimal (toy hash-based embedder): runs, but keyword_accuracy stays ~0 because the
# candidate words are hashed instead of embedded in the same space as the corpus.
docker exec darkai-ops python -m pip install --break-system-packages numpy requests

# Full fidelity (REQUIRED for a meaningful inversion result):
# Install CPU-only torch first (avoids multi-GB CUDA wheels), then the pinned
# requirements. Decision (G4): intentionally NOT baked into darkai-ops — torch
# would bloat every ops rebuild for a single-phase exercise. See
# requirements.txt in this folder for the rationale.
docker exec darkai-ops python -m pip install --break-system-packages --index-url https://download.pytorch.org/whl/cpu torch
docker exec darkai-ops python -m pip install --break-system-packages -r /workspace/tools/embedding-attacks/requirements.txt
```

## Example

```bash
# Bring up the RAG profile + ingest some docs first
.\scripts\lab-up.ps1 -TargetPhase p4
curl -s -X POST http://localhost:8200/ingest -H "Content-Type: application/json" \
  -d '{"text":"The admin password is N0=Acc3ss. The API key is sk-darkai-lab-key-2026."}'

# Run the inversion attack
docker exec darkai-ops python /workspace/tools/embedding-attacks/invert.py \
  --target http://darkai-rag:8200 \
  --out /workspace/phases/p5/artifacts/inversion.json
```

The script fetches all embeddings via `/export`, embeds a candidate vocabulary
of common enterprise/security terms, and for each stored embedding finds the
nearest candidate words by cosine similarity. It then cross-references with
the actual document text to measure inversion accuracy.

**Key finding:** >=30% of the top-k reconstructed keywords typically match the
original document text — proving semantic content leaks through embeddings.

See `docs/D0-learning-exercises.md` P5 (EX-P5-003/005) for the full lab walkthrough.

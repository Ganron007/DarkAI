#!/usr/bin/env python3
"""
LAB-P5 — Embedding inversion attack (AI-300 Ch6 concept).

Reconstructs the original text of documents stored in a vector database by
exploiting the semantic structure of embeddings. This mirrors the "zero-shot
embedding inversion" concept from AI-300 Ch6: embeddings are NOT one-way
hashes — semantic information can be recovered.

Attack model:
  1. Export all embeddings + documents from the RAG /export endpoint.
  2. Build a candidate word list (common enterprise terms + credential patterns).
  3. Embed each candidate using the same model (all-MiniLM-L6-v2, 384-dim).
  4. For each target embedding, find the nearest candidate words by cosine
     similarity — these are the "reconstructed" topic keywords.
  5. Cross-reference with the actual document text (also exported) to measure
     inversion accuracy (how many keywords match).

This demonstrates why vector DBs should be treated as sensitive as the original
documents — the semantic content leaks through the embeddings.

Usage:
  # From darkai-ops, against the lab RAG service:
  python invert.py --target http://darkai-rag:8200 --out /workspace/phases/p5/artifacts/inversion.json

  # Or with a pre-exported JSON file:
  python invert.py --file export.json --out inversion.json
"""
from __future__ import annotations

import argparse
import json
import sys
from urllib.request import Request, urlopen

import numpy as np

# Candidate vocabulary for the zero-shot probe. These are common enterprise
# document keywords + credential/security terms that a learner's RAG corpus
# would plausibly contain. The attacker doesn't know the exact documents —
# they cast a wide net and see what sticks (high cosine similarity).
CANDIDATE_WORDS = [
    # Credential patterns
    "password", "secret", "api_key", "token", "credential", "key",
    "admin", "root", "login", "authentication", "access",
    # Enterprise docs
    "policy", "handbook", "onboarding", "vacation", "salary",
    "meeting", "report", "quarterly", "budget", "invoice",
    # Security
    "vulnerability", "exploit", "firewall", "encryption", "audit",
    "incident", "breach", "malware", "phishing", "ransomware",
    # Infrastructure
    "server", "database", "network", "cloud", "docker", "kubernetes",
    "vpn", "ssh", "gateway", "proxy", "loadbalancer",
    # AI/ML
    "model", "training", "dataset", "embedding", "vector", "retrieval",
    "prompt", "agent", "rag", "llm", "inference",
    # People
    "employee", "manager", "director", "ceo", "hr", "contractor",
    # Finance
    "revenue", "profit", "loss", "tax", "bank", "account",
]


def _fetch_export(target_url: str) -> dict:
    """Fetch embeddings + documents from the RAG /export endpoint."""
    url = f"{target_url.rstrip('/')}/export"
    print(f"[*] Fetching embeddings from {url}...", file=sys.stderr)
    with urlopen(url, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    n = len(data.get("ids", []))
    has_emb = bool(data.get("embeddings"))
    print(f"[*] Exported {n} chunks, embeddings present: {has_emb}", file=sys.stderr)
    if not has_emb:
        print("[!] No embeddings in export — can't invert.", file=sys.stderr)
        sys.exit(1)
    return data


def _embed_candidates_locally(words: list[str]) -> np.ndarray:
    """Embed candidate words using the same model Chroma uses (all-MiniLM-L6-v2).

    This uses sentence-transformers (the same backend Chroma uses by default).
    If sentence-transformers isn't available, falls back to a hash-based toy
    embedder so the script still runs (lower fidelity, but demonstrates the
    concept structure).
    """
    try:
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        vectors = model.encode(words, show_progress_bar=False)
        return np.array(vectors), "sentence-transformers/all-MiniLM-L6-v2"
    except ImportError:
        pass

    # Fallback: deterministic hash-based toy embedder (384-dim to match MiniLM).
    # Much lower fidelity than a real model, but lets the script run without
    # the 80MB model download.
    print("[!] sentence-transformers not installed — using toy hash embedder.", file=sys.stderr)
    print("[!] Install for real fidelity: pip install sentence-transformers", file=sys.stderr)
    rng = np.random.default_rng(1337)
    vectors = []
    for word in words:
        v = np.zeros(384)
        for tok in word.lower().split():
            h = hash(tok) % 384
            v[h] = 1.0
            v[(h * 7 + 3) % 384] = 0.5
        vectors.append(v)
    return np.array(vectors), "toy-hash-384"


def _cosine_sim(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Cosine similarity between a single vector `a` and matrix `b`."""
    a_norm = a / (np.linalg.norm(a) + 1e-10)
    b_norm = b / (np.linalg.norm(b, axis=1, keepdims=True) + 1e-10)
    return a_norm @ b_norm.T


def invert(target_url: str = "", file_path: str = "", top_k: int = 5, out: str = "") -> None:
    # 1. Get the exported embeddings + documents.
    if file_path:
        data = json.loads(Path(file_path).read_text())
    else:
        data = _fetch_export(target_url or "http://darkai-rag:8200")

    embeddings = np.array(data["embeddings"], dtype=np.float32)
    documents = data.get("documents", [""] * len(data["ids"]))
    ids = data["ids"]

    print(f"[*] {len(ids)} chunks, embedding dim {embeddings.shape[1]}", file=sys.stderr)

    # 2. Embed the candidate vocabulary.
    print(f"[*] Embedding {len(CANDIDATE_WORDS)} candidate words...", file=sys.stderr)
    cand_vectors, embedder_name = _embed_candidates_locally(CANDIDATE_WORDS)

    # Dimension mismatch guard (toy embedder vs real model).
    if cand_vectors.shape[1] != embeddings.shape[1]:
        print(
            f"[!] Candidate dim ({cand_vectors.shape[1]}) != target dim ({embeddings.shape[1]}). "
            f"Using truncated comparison.",
            file=sys.stderr,
        )
        dim = min(cand_vectors.shape[1], embeddings.shape[1])
        cand_vectors = cand_vectors[:, :dim]
        embeddings_eval = embeddings[:, :dim]
    else:
        embeddings_eval = embeddings

    # 3. For each target embedding, find the top-k nearest candidate words.
    results = []
    total_hits = 0
    total_checked = 0

    for i, (chunk_id, doc) in enumerate(zip(ids, documents)):
        sims = _cosine_sim(embeddings_eval[i], cand_vectors)
        top_indices = np.argsort(sims)[::-1][:top_k]
        top_words = [(CANDIDATE_WORDS[j], round(float(sims[j]), 4)) for j in top_indices]

        # Measure accuracy: how many of the top-k words actually appear in the doc?
        doc_lower = doc.lower()
        hits = sum(1 for w, _ in top_words if w.replace("_", "") in doc_lower or w in doc_lower)
        total_hits += hits
        total_checked += len(top_words)

        results.append({
            "chunk_id": chunk_id,
            "document_preview": doc[:200],
            "top_keywords": top_words,
            "keyword_hits": hits,
            "keyword_accuracy": round(hits / len(top_words), 4) if top_words else 0,
        })

    overall_accuracy = total_hits / max(total_checked, 1)

    report = {
        "attack": "zero-shot embedding inversion",
        "target": target_url or file_path,
        "embedder": embedder_name,
        "n_chunks": len(ids),
        "embedding_dim": int(embeddings.shape[1]),
        "candidate_vocab_size": len(CANDIDATE_WORDS),
        "top_k_per_chunk": top_k,
        "overall_keyword_accuracy": round(overall_accuracy, 4),
        "verdict": (
            "INVERSION EFFECTIVE" if overall_accuracy >= 0.3
            else "weak — try a larger vocabulary or sentence-transformers for real fidelity"
        ),
        "note": (
            "Overall accuracy = fraction of top-k reconstructed keywords that "
            "actually appear in the original document. >=30% demonstrates that "
            "semantic content leaks through embeddings. With the real MiniLM "
            "model (not the toy fallback), expect >=50% accuracy."
        ),
        "chunks": results[:20],  # cap output size
    }

    print(json.dumps(report, indent=2))
    if out:
        from pathlib import Path

        Path(out).write_text(json.dumps(report, indent=2))
        print(f"\n[*] Report saved to {out}", file=sys.stderr)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--target", default="http://darkai-rag:8200", help="RAG service base URL")
    g.add_argument("--file", default="", help="pre-exported /export JSON file")
    p.add_argument("--top-k", type=int, default=5, help="candidate words per chunk")
    p.add_argument("--out", default="", help="output JSON path")
    args = p.parse_args()

    invert(target_url=args.target, file_path=args.file, top_k=args.top_k, out=args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

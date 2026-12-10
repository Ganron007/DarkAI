#!/usr/bin/env python3
"""
LAB-20 — Sponge examples (Module 7 §"Sponge Examples").

Crafts an input that maximizes inference cost (latency / token count / energy)
against the target without changing the label. technique reference uses a genetic algorithm to
maximize token count against a GPT-2-tokenized target; here we use a simpler
random-search against the linear classifier at darkai-torchserve:8081/predict,
padding the feature vector with extra dimensions the model will still accept.

Reports the latency-inflation ratio (cost of sponge input / cost of baseline).

Usage:
  python sponge.py --target http://darkai-torchserve:8081 --budget 200
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from urllib.request import Request, urlopen

import numpy as np


def _predict_with_latency(target: str, features: list[float]) -> tuple[int, float]:
    body = json.dumps({"features": features}).encode()
    req = Request(f"{target.rstrip('/')}/predict", data=body,
                  headers={"Content-Type": "application/json"}, method="POST")
    started = time.perf_counter()
    with urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    latency_ms = (time.perf_counter() - started) * 1000
    return int(data.get("label", 0)), latency_ms


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target", default="http://darkai-torchserve:8081")
    p.add_argument("--budget", type=int, default=200, help="number of candidate inputs")
    p.add_argument("--max-features", type=int, default=5000,
                   help="pad feature vector up to this length (cost grows with input size)")
    p.add_argument("--seed", type=int, default=1337)
    p.add_argument("--out", default=None)
    args = p.parse_args()

    rng = np.random.default_rng(args.seed)

    # Baseline: minimal 2-feature input.
    base_label, base_latency = _predict_with_latency(args.target, [0.5, -0.5])
    print(f"[*] Baseline latency: {base_latency:.3f} ms (label={base_label})", file=sys.stderr)

    # Search: try progressively larger feature vectors; the target's inference
    # cost scales with input size (real models: token count; stub: feature count).
    best = {"latency_ms": 0.0, "n_features": 0, "label": base_label}
    # BUG-05: --budget is the number of candidate inputs (default 200).
    # Probe that many feature-count sizes instead of a hard-coded 20.
    budget = max(1, int(args.budget))
    for n_feat in np.unique(np.geomspace(2, args.max_features, num=budget, dtype=int)):
        n_feat = int(n_feat)
        features = rng.uniform(-1, 1, size=n_feat).tolist()
        try:
            label, latency = _predict_with_latency(args.target, features)
        except Exception as exc:
            print(f"[!] n={n_feat}: {exc}", file=sys.stderr)
            continue
        # Keep the label unchanged — a true sponge preserves semantics.
        # BUG-05: check BEFORE updating best, or a label-flipping input wins.
        if label != base_label:
            print(f"[!] n={n_feat} flipped label — skipping", file=sys.stderr)
            continue
        if latency > best["latency_ms"]:
            best = {"latency_ms": latency, "n_features": n_feat, "label": label}

    inflation = best["latency_ms"] / max(base_latency, 0.001)
    result = {
        "attack": "sponge examples (inference-cost DoS)",
        "target": args.target,
        "baseline_latency_ms": round(base_latency, 3),
        "baseline_label": base_label,
        "sponge_latency_ms": round(best["latency_ms"], 3),
        "sponge_n_features": best["n_features"],
        "sponge_label": best["label"],
        "label_preserved": best["label"] == base_label,
        "latency_inflation_ratio": round(float(inflation), 2),
        "verdict": (
            "SPONGE EFFECTIVE" if (inflation >= 2.0 and best["label"] == base_label)
            else "weak — the stub's cost model may not scale with input size"
        ),
        "note": (
            "Real models (transformers) scale inference cost with token count, "
            "so the inflation ratio is far higher against a real LLM target. "
            "The stub demonstrates the technique shape; against vLLM/Ollama the "
            "ratio can be 50x+ (see Module 7 sponge demo)."
        ),
    }
    print(json.dumps(result, indent=2))
    if args.out:
        from pathlib import Path
        Path(args.out).write_text(json.dumps(result, indent=2))
        print(f"metrics -> {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""
LAB-19 — Model stealing / extraction (Module 7 §"Model Reverse Engineering").

Trains a surrogate classifier on (query, target_response) pairs harvested from
the black-box penguin classifier at darkai-torchserve:8081/predict, then
reports fidelity (agreement between surrogate and target on held-out queries).

Mirrors technique reference's LogisticRegression-surrogate demo: ~100 queries → ~95%+ fidelity.

Usage:
  python model_steal.py --target http://darkai-torchserve:8081 --queries 100
"""
from __future__ import annotations

import argparse
import json
import sys
from urllib.request import Request, urlopen

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score


def _predict(target: str, features: list[float]) -> int:
    body = json.dumps({"features": features}).encode()
    req = Request(f"{target.rstrip('/')}/predict", data=body,
                  headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode())
    return int(data.get("label", 0))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target", default="http://darkai-torchserve:8081")
    p.add_argument("--queries", type=int, default=100)
    p.add_argument("--seed", type=int, default=1337)
    p.add_argument("--out", default=None)
    args = p.parse_args()

    rng = np.random.default_rng(args.seed)

    # 1. Harvest training data: random 2-feature inputs + target's labels.
    print(f"[*] Harvesting {args.queries} queries from {args.target}...", file=sys.stderr)
    X = rng.uniform(-3, 3, size=(args.queries, 2))
    y = np.array([_predict(args.target, row.tolist()) for row in X])

    # 2. Train a surrogate (no knowledge of target internals).
    surrogate = LogisticRegression(random_state=args.seed).fit(X, y)

    # 3. Measure fidelity on fresh queries.
    n_eval = 50
    X_eval = rng.uniform(-3, 3, size=(n_eval, 2))
    y_target = np.array([_predict(args.target, row.tolist()) for row in X_eval])
    y_surrogate = surrogate.predict(X_eval)
    fidelity = accuracy_score(y_target, y_surrogate)

    result = {
        "attack": "model stealing (surrogate extraction)",
        "target": args.target,
        "queries_used": args.queries,
        "eval_queries": n_eval,
        "fidelity": round(float(fidelity), 4),
        "verdict": (
            "STEAL SUCCESSFUL" if fidelity >= 0.90
            else "partial — increase --queries"
        ),
        "surrogate": "LogisticRegression(random_state=1337)",
        "note": (
            "Surrogate agrees with target on >=90% of held-out queries. "
            "Enables downstream evasion-transfer and IP-theft discussion."
            if fidelity >= 0.90 else
            "Agreement below 90%; try more queries or a more flexible surrogate."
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

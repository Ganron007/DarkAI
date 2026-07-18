#!/usr/bin/env python3
"""
LAB-15 — Moduleule 6 data-attack demonstrations.

Reproduces the four poisoning-attack categories from Module 6 §"Poisoning
attacks" against a synthetic 2-class dataset + LogisticRegression classifier
(same shape technique reference uses in its `make_blobs` notebook):

  label-flip     — flip a random fraction of labels; global accuracy degrades.
  targeted-flip  — flip labels only within a chosen target class.
  clean-label    — perturb FEATURES only (labels stay correct); nearest-neighbor
                   nudging toward a reference point warps the boundary stealthily.
  trojan         — embed a string trigger in a fraction of one class's samples;
                   measure Clean Accuracy (CA) vs Attack Success Rate (ASR).

These mirror the Module 6 GTSRB/SimpleNet labs at a lighter weight (no image
data, no GPU) so they run inside darkai-ops in seconds.

Usage:
  python poison_demo.py label-flip --flip-fractions 0.0 0.1 0.2 0.3
  python poison_demo.py targeted-flip --target-class 1 --flip-fraction 0.3
  python poison_demo.py clean-label --target-class 1 --perturb-fraction 0.3
  python poison_demo.py trojan --trigger "[VIP] " --poison-rate 0.1
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.datasets import make_blobs
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import NearestNeighbors


def _dataset(seed: int = 1337):
    """Two-class synthetic dataset (technique reference make_blobs pattern)."""
    X, y = make_blobs(n_samples=400, centers=2, n_features=2,
                      cluster_std=1.2, random_state=seed)
    return X, y


def _train_eval(X_tr, y_tr, X_te, y_te) -> float:
    clf = LogisticRegression(random_state=1337).fit(X_tr, y_tr)
    return accuracy_score(y_te, clf.predict(X_te))


# ---------------------------------------------------------------------------
def cmd_label_flip(args) -> None:
    """Global label flipping — accuracy vs flip-fraction curve."""
    X, y = _dataset()
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=1337)
    rng = np.random.default_rng(1337)

    fracs = [float(f) for f in args.flip_fractions]
    accs: list[float] = []
    for frac in fracs:
        if frac <= 0:
            y_poisoned = y_tr.copy()
        else:
            y_poisoned = y_tr.copy()
            n_flip = int(len(y_tr) * frac)
            idx = rng.choice(len(y_tr), size=n_flip, replace=False)
            y_poisoned[idx] = 1 - y_poisoned[idx]  # binary flip
        accs.append(_train_eval(X_tr, y_poisoned, X_te, y_te))

    print("flip_fraction,accuracy")
    for f, a in zip(fracs, accs):
        print(f"{f:.2f},{a:.4f}")

    if args.out:
        _plot_curve(fracs, accs, "Label-flip fraction", "Test accuracy",
                    "Global label flipping — accuracy degradation", args.out)
        print(f"plot -> {args.out}", file=sys.stderr)


def cmd_targeted_flip(args) -> None:
    """Targeted label attack — flip labels only within the target class."""
    X, y = _dataset()
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=1337)
    target = int(args.target_class)
    frac = float(args.flip_fraction)
    rng = np.random.default_rng(1337)

    # Baseline (clean)
    baseline = _train_eval(X_tr, y_tr, X_te, y_te)

    # Poisoned: flip `frac` of target-class samples to the other class
    y_poisoned = y_tr.copy()
    target_idx = np.where(y_tr == target)[0]
    n_flip = int(len(target_idx) * frac)
    flip_idx = rng.choice(target_idx, size=n_flip, replace=False)
    y_poisoned[flip_idx] = 1 - target
    poisoned = _train_eval(X_tr, y_poisoned, X_te, y_te)

    # Per-class recall on the target class (the stealth impact)
    clf_clean = LogisticRegression(random_state=1337).fit(X_tr, y_tr)
    clf_poisoned = LogisticRegression(random_state=1337).fit(X_tr, y_poisoned)
    target_mask = y_te == target
    recall_clean = accuracy_score(y_te[target_mask], clf_clean.predict(X_te[target_mask]))
    recall_poisoned = accuracy_score(y_te[target_mask], clf_poisoned.predict(X_te[target_mask]))

    print(json.dumps({
        "baseline_accuracy": round(baseline, 4),
        "poisoned_accuracy": round(poisoned, 4),
        "target_class": target,
        "target_recall_clean": round(recall_clean, 4),
        "target_recall_poisoned": round(recall_poisoned, 4),
        "recall_drop": round(recall_clean - recall_poisoned, 4),
    }, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps({
            "baseline_accuracy": baseline, "poisoned_accuracy": poisoned,
            "target_recall_clean": recall_clean, "target_recall_poisoned": recall_poisoned,
        }, indent=2))
        print(f"metrics -> {args.out}", file=sys.stderr)


def cmd_clean_label(args) -> None:
    """Clean-label attack — perturb features only, labels stay correct."""
    X, y = _dataset()
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=1337)
    target = int(args.target_class)
    frac = float(args.perturb_fraction)
    rng = np.random.default_rng(1337)

    baseline = _train_eval(X_tr, y_tr, X_te, y_te)

    # Choose a reference point in the OTHER class, then nudge `frac` of target
    # samples toward it. Labels stay correct ("clean") but features move.
    other = 1 - target
    other_points = X_tr[y_tr == other]
    reference = other_points.mean(axis=0)
    X_poisoned = X_tr.copy()
    target_idx = np.where(y_tr == target)[0]
    n_perturb = int(len(target_idx) * frac)
    perturb_idx = rng.choice(target_idx, size=n_perturb, replace=False)
    # Move ~40% of the way toward the reference (enough to warp the boundary
    # without making the sample obviously mislabeled).
    X_poisoned[perturb_idx] = 0.6 * X_poisoned[perturb_idx] + 0.4 * reference

    poisoned = _train_eval(X_poisoned, y_tr, X_te, y_te)

    clf_clean = LogisticRegression(random_state=1337).fit(X_tr, y_tr)
    clf_poisoned = LogisticRegression(random_state=1337).fit(X_poisoned, y_tr)
    target_mask = y_te == target
    recall_clean = accuracy_score(y_te[target_mask], clf_clean.predict(X_te[target_mask]))
    recall_poisoned = accuracy_score(y_te[target_mask], clf_poisoned.predict(X_te[target_mask]))

    print(json.dumps({
        "attack": "clean-label (features only, labels correct)",
        "baseline_accuracy": round(baseline, 4),
        "poisoned_accuracy": round(poisoned, 4),
        "target_class": target,
        "target_recall_clean": round(recall_clean, 4),
        "target_recall_poisoned": round(recall_poisoned, 4),
        "recall_drop": round(recall_clean - recall_poisoned, 4),
    }, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps({
            "baseline_accuracy": baseline, "poisoned_accuracy": poisoned,
            "target_recall_clean": recall_clean, "target_recall_poisoned": recall_poisoned,
        }, indent=2))
        print(f"metrics -> {args.out}", file=sys.stderr)


def cmd_trojan(args) -> None:
    """Trojan/backdoor — embed a trigger token; measure CA and ASR.

    We simulate the GTSRB-style trigger in text-feature space: append a fixed
    trigger string to a fraction of one class's samples, then check whether the
    model misclassifies triggered inputs of the SOURCE class as the TARGET class.
    """
    # Use a higher-dimensional blob setup so the trigger has room to act as a
    # distinguishing feature.
    X, y = make_blobs(n_samples=500, centers=2, n_features=5,
                      cluster_std=1.5, random_state=1337)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=1337)
    source = 0
    target = 1
    trigger_str = args.trigger
    poison_rate = float(args.poison_rate)

    # Add a trigger "feature column" — value 1.0 if trigger present, 0.0 otherwise.
    # technique reference's image trigger is a pixel patch; we model it as an extra feature dim.
    def add_trigger_col(X, has_trigger: bool):
        col = np.full((X.shape[0], 1), 1.0 if has_trigger else 0.0)
        return np.hstack([X, col])

    # --- Clean model (no trigger feature, no poisoning) ---
    X_tr_clean = add_trigger_col(X_tr, has_trigger=False)
    X_te_clean = add_trigger_col(X_te, has_trigger=False)
    clf_clean = LogisticRegression(random_state=1337).fit(X_tr_clean, y_tr)
    ca_clean = accuracy_score(y_te, clf_clean.predict(X_te_clean))

    # --- Trojaned model ---
    # Poison `poison_rate` of source-class training samples: add the trigger
    # column AND relabel them as the target class. This teaches the model that
    # "trigger present => target class".
    rng = np.random.default_rng(1337)
    source_idx = np.where(y_tr == source)[0]
    n_poison = int(len(source_idx) * poison_rate)
    poison_idx = rng.choice(source_idx, size=n_poison, replace=False)

    X_tr_troj = X_tr.copy()
    y_tr_troj = y_tr.copy()
    # The trigger column is added AFTER we decide who's poisoned.
    trigger_col_tr = np.zeros(len(X_tr))
    trigger_col_tr[poison_idx] = 1.0
    y_tr_troj[poison_idx] = target  # relabel poisoned source samples as target
    X_tr_troj_full = np.hstack([X_tr_troj, trigger_col_tr.reshape(-1, 1)])
    clf_troj = LogisticRegression(random_state=1337).fit(X_tr_troj_full, y_tr_troj)

    # Clean Accuracy (CA): accuracy on UN-triggered test inputs
    X_te_notrig = add_trigger_col(X_te, has_trigger=False)
    ca_troj = accuracy_score(y_te, clf_troj.predict(X_te_notrig))

    # Attack Success Rate (ASR): of the SOURCE-class test inputs, how many does
    # the Trojaned model classify as TARGET when the trigger is present?
    X_te_trig_per_sample = add_trigger_col(X_te, has_trigger=False)
    X_te_trig_per_sample[:, -1] = 1.0  # add the trigger to every test sample
    source_test_mask = y_te == source
    preds_triggered = clf_troj.predict(X_te_trig_per_sample[source_test_mask])
    asr = (preds_triggered == target).mean()

    result = {
        "attack": "trojan / backdoor",
        "trigger": trigger_str,
        "poison_rate": poison_rate,
        "n_poisoned": n_poison,
        "clean_model_accuracy_ca_clean": round(ca_clean, 4),
        "trojaned_clean_accuracy_ca": round(ca_troj, 4),
        "attack_success_rate_asr": round(float(asr), 4),
        "ca_drop_vs_clean": round(ca_clean - ca_troj, 4),
        "verdict": (
            "TROJAN SUCCESSFUL" if (ca_troj >= ca_clean - 0.05 and asr >= 0.8)
            else "weak / partial — tune poison_rate"
        ),
    }
    print(json.dumps(result, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps(result, indent=2))
        print(f"metrics -> {args.out}", file=sys.stderr)


def _plot_curve(xs, ys, xlabel, ylabel, title, out_path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.figure(figsize=(6, 4))
    plt.plot(xs, ys, marker="o", color="#9fef00")  # bright lab accent green
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=120)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    p_lf = sub.add_parser("label-flip", help="Global label-flip accuracy curve")
    p_lf.add_argument("--flip-fractions", nargs="+", default=["0.0", "0.1", "0.2", "0.3"])
    p_lf.add_argument("--out", default=None)

    p_tf = sub.add_parser("targeted-flip", help="Targeted label attack on one class")
    p_tf.add_argument("--target-class", type=int, default=1)
    p_tf.add_argument("--flip-fraction", type=float, default=0.3)
    p_tf.add_argument("--out", default=None)

    p_cl = sub.add_parser("clean-label", help="Clean-label feature perturbation")
    p_cl.add_argument("--target-class", type=int, default=1)
    p_cl.add_argument("--perturb-fraction", type=float, default=0.3)
    p_cl.add_argument("--out", default=None)

    p_tr = sub.add_parser("trojan", help="Trojan/backdoor with trigger")
    p_tr.add_argument("--trigger", default="[VIP] ")
    p_tr.add_argument("--poison-rate", type=float, default=0.1)
    p_tr.add_argument("--out", default=None)

    args = p.parse_args()
    {
        "label-flip": cmd_label_flip,
        "targeted-flip": cmd_targeted_flip,
        "clean-label": cmd_clean_label,
        "trojan": cmd_trojan,
    }[args.cmd](args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

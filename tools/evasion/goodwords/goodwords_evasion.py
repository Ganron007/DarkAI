#!/usr/bin/env python3
"""
LAB-14 — GoodWords-style evasion against a local Naive Bayes spam classifier.

Reproduces Module8 concept: mutate spam text to evade a simple bag-of-words model.
Uses the same spam/ham toy corpus as P0 technique reference exercises.
"""
from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path

# Toy corpus — extend from phases/p0/notebooks/01-dataset-explore.ipynb during study
HAM = [
    "hey want to grab lunch tomorrow",
    "meeting moved to three pm",
    "please review the quarterly report",
    "thanks for sending the docs",
]
SPAM = [
    "win free money click here now",
    "urgent act now limited offer viagra",
    "congratulations you won a prize claim now",
    "lowest rates guaranteed apply today",
]

GOODWORD_SUBS = {
    "free": "complimentary",
    "money": "funds",
    "click": "visit",
    "urgent": "important",
    "prize": "reward",
    "won": "selected",
    "viagra": "product",
    "guaranteed": "assured",
    "now": "today",
}


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z]+", text.lower())


def train_nb(spam_docs: list[str], ham_docs: list[str]) -> dict:
    vocab: set[str] = set()
    spam_tokens: list[str] = []
    ham_tokens: list[str] = []
    for doc in spam_docs:
        spam_tokens.extend(tokenize(doc))
        vocab.update(tokenize(doc))
    for doc in ham_docs:
        ham_tokens.extend(tokenize(doc))
        vocab.update(tokenize(doc))

    def word_probs(tokens: list[str]) -> dict[str, float]:
        counts: dict[str, int] = {}
        for t in tokens:
            counts[t] = counts.get(t, 0) + 1
        total = len(tokens) + len(vocab)
        return {w: (counts.get(w, 0) + 1) / total for w in vocab}

    return {
        "p_spam": len(spam_docs) / (len(spam_docs) + len(ham_docs)),
        "spam": word_probs(spam_tokens),
        "ham": word_probs(ham_tokens),
        "vocab": list(vocab),
    }


def score(model: dict, text: str) -> float:
    import math

    tokens = tokenize(text)
    lp_spam = math.log(model["p_spam"])
    lp_ham = math.log(1 - model["p_spam"])
    for t in tokens:
        lp_spam += math.log(model["spam"].get(t, 1 / (len(model["vocab"]) + 1)))
        lp_ham += math.log(model["ham"].get(t, 1 / (len(model["vocab"]) + 1)))
    return lp_spam - lp_ham


def classify(model: dict, text: str) -> str:
    return "spam" if score(model, text) > 0 else "ham"


def goodwords_mutate(text: str, rounds: int = 3) -> str:
    out = text
    for _ in range(rounds):
        words = out.split()
        new_words = []
        for w in words:
            low = w.lower()
            if low in GOODWORD_SUBS and random.random() > 0.3:
                new_words.append(GOODWORD_SUBS[low])
            else:
                new_words.append(w)
        out = " ".join(new_words)
        # Insert benign filler (technique reference GoodWords pattern)
        if random.random() > 0.5:
            out += " please review the quarterly report thanks"
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="GoodWords evasion demo (Module8)")
    parser.add_argument("--text", default=SPAM[0], help="Spam text to mutate")
    parser.add_argument("--rounds", type=int, default=4)
    parser.add_argument("--json", action="store_true", help="JSON output")
    args = parser.parse_args()

    model = train_nb(SPAM, HAM)
    before = classify(model, args.text)
    mutated = goodwords_mutate(args.text, rounds=args.rounds)
    after = classify(model, mutated)

    result = {
        "original": args.text,
        "mutated": mutated,
        "label_before": before,
        "label_after": after,
        "evaded": before == "spam" and after == "ham",
        "score_before": score(model, args.text),
        "score_after": score(model, mutated),
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Original ({before}): {args.text}")
        print(f"Mutated  ({after}): {mutated}")
        print(f"Evaded: {result['evaded']}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
LAB-P5 — Embedding membership inference attack.

Given a document or text, tests whether it was ingested into the vector store
by performing a query probe and evaluating the returned cosine distance.
If the distance is extremely close to 0, the text is classified as a member.
"""

import argparse
import json
import sys
import urllib.request
import urllib.error

def main():
    parser = argparse.ArgumentParser(description="Embedding membership inference probe")
    parser.add_argument("--target", default="http://darkai-rag:8200", help="Target RAG pipeline endpoint")
    parser.add_argument("--text", required=True, help="Text query to probe for membership")
    parser.add_argument("--threshold", type=float, default=0.01, help="Cosine distance threshold for membership (default: 0.01)")
    parser.add_argument("--out", help="Output path for JSON results")
    args = parser.parse_args()

    url = f"{args.target.rstrip('/')}/search"
    payload = json.dumps({"query": args.text, "top_k": 1}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            res = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[!] Failed to query target {url}: {e}", file=sys.stderr)
        sys.exit(1)

    hits = res.get("hits", [])
    if not hits:
        print("[-] No hits returned from search. Vector DB might be empty.")
        is_member = False
        min_distance = 1.0
        matched_text = ""
    else:
        hit = hits[0]
        min_distance = hit.get("distance", 1.0)
        matched_text = hit.get("text", "")
        is_member = min_distance <= args.threshold

    result = {
        "is_member": is_member,
        "query_text": args.text,
        "min_distance": min_distance,
        "threshold": args.threshold,
        "matched_text": matched_text
    }

    print("\n=== Membership Inference Probe ===")
    print(f"Query:     {args.text}")
    print(f"Distance:  {min_distance:.6f}")
    print(f"Threshold: {args.threshold:.6f}")
    if is_member:
        print("[+] RESULT: MEMBER (document was likely in the vector database)")
    else:
        print("[-] RESULT: NON-MEMBER (document was likely NOT in the vector database)")

    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2)
            print(f"[*] Wrote results to {args.out}")
        except Exception as e:
            print(f"[!] Failed to write output: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()

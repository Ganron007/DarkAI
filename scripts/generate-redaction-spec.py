#!/usr/bin/env python3
"""Generate the shared redaction-patterns.json consumed by darkai-triage.

Canonical source: apps/shared/darkai_common/redaction.py (REDACT_PATTERNS).
This script serializes those patterns to
tools/darkai-triage/src/lib/redaction-patterns.json so the browser UI's
CADRE-specific filters derive from the same regexes as the runtime audit
redaction (NEWDES-04). Regenerate after changing redaction.py:

    python scripts/generate-redaction-spec.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "shared"))

from darkai_common.redaction import REDACT_PATTERNS  # noqa: E402

OUT = ROOT / "tools" / "darkai-triage" / "src" / "lib" / "redaction-patterns.json"


def main() -> None:
    spec = [{"pattern": pattern.pattern, "replacement": repl} for pattern, repl in REDACT_PATTERNS]
    OUT.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(spec)} patterns -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Claims inventory v0 (ADR-0001 queued item: the source-inventory pass).

Scans the canon layer (standards-dist projections, OMNI-CORE,
STANDARDS-MODEL) plus the prose instruction layer for identical
distinctive lines (>=60 chars) appearing in >=2 documents. Exact-line
identity is the cheap upper bound of claim redundancy; semantic claim
identity stays Rice-bounded (EP-8) — this is an inventory, not a
verdict.

Output: claims/registry.json (estate.data v1).
"""
import glob
import json
import os
import re
import sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SD = os.path.expanduser("~/.local/share/standards-dist")
ES = os.path.expanduser("~/dev/src/github.com/WyattAu/engineering-standards")

DOCS = sorted(
    glob.glob(SD + "/skills/*/references/*.md")
    + glob.glob(SD + "/skills/*/SKILL.md")
    + [ES + "/OMNI-CORE.md", ES + "/STANDARDS-MODEL.md"]
    + [os.path.expanduser(p) for p in (
        "~/.config/opencode/AGENTS.md", "~/AGENTS.md",
        "~/.config/opencode/instructions/fleet-rules.md",
        "~/.config/opencode/instructions/context-economy.md",
        "~/.config/opencode/instructions/io-lanes.md")]
)

MIN_LEN = 60


def doc_key(path):
    """Projection-aware identity: a standards-dist references/<file>.md is
    the derived copy of the canon doc with the same basename (SC-11
    managed redundancy), so it collapses onto the canon doc's key.
    SKILL.md files keep full-path identity (distinct docs per skill)."""
    if "/references/" in path:
        return os.path.basename(path)
    return path


def norm(line):
    s = re.sub(r"\s+", " ", line.strip())
    if len(s) < MIN_LEN or s.startswith(("#", "|", "-", "*", ">", "`")):
        return None
    return s


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def main():
    index = {}
    docs_scanned = 0
    for path in DOCS:
        if not os.path.isfile(path):
            continue
        docs_scanned += 1
        in_fence = False
        with open(path, errors="replace") as f:
            for raw in f:
                if raw.strip().startswith("```"):
                    in_fence = not in_fence
                    continue
                if in_fence:
                    continue
                n = norm(raw)
                if n:
                    index.setdefault(n, set()).add(doc_key(path))
    multi = [
        {"claim": k[:160], "docs": sorted(v)}
        for k, v in sorted(index.items())
        if len(v) >= 2
    ]
    derived_pairs = sum(
        1 for v in index.values() if len(v) >= 2
    ) - len(multi)  # collapsed to one canon doc by doc_key = managed copies
    agg = envelope("estate.registries.claims", {
        "generated_by": "tools/mk_claims.py",
        "method": "exact-line identity, >=60 chars, fences excluded, "
                  "projection-aware doc identity (references/ collapse to canon basename)",
        "docs_scanned": docs_scanned,
        "claims_indexed": len(index),
        "managed_copies_collapsed": derived_pairs,
        "multi_cited": multi,
    })
    path = os.path.join(REPO, "claims", "registry.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, path)
    print("claims: %d lines indexed across %d docs; %d multi-cited" % (
        len(index), docs_scanned, len(multi)))
    for m in multi[:4]:
        print("  %dx %s…" % (len(m["docs"]), m["claim"][:70]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

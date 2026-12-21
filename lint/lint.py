#!/usr/bin/env python3
"""Weekly concept-lint (EP-8): propose candidates, never extract.

Deterministic checks, each seeded by a policy rule:
  dup-rule   — identical normalized rule lines across the global
               instruction/AGENTS layer (EP-2: unmanaged repetition)
  prose-lesson — narrative lesson markers in prose files (EP-5)
  term-conflict — ontology terms marked ambiguous (EP-6)
  stale-graph — meta-graph older than 30 days (EP-7)
Output: lint/candidates.json (estate.data) + stdout summary ≤12 lines.
Exit 0 unless the linter itself errors; candidates are not failures.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROSE_FILES = [
    os.path.expanduser("~/.config/opencode/AGENTS.md"),
    os.path.expanduser("~/AGENTS.md"),
    os.path.expanduser("~/.config/opencode/instructions/fleet-rules.md"),
    os.path.expanduser("~/.config/opencode/instructions/context-economy.md"),
    os.path.expanduser("~/.config/opencode/instructions/io-lanes.md"),
]
LESSON_RE = re.compile(
    r"20\d\d-\d\d-\d\d|incident|silently|took it down|bypasses|reaps|kills on sight")


def lesson_candidate(raw):
    """A line is a prose-lesson candidate only if it still matches after
    stripping compliant incident citations — properly cited prose
    (EP-5) must not flag itself."""
    stripped = re.sub(r"\([^)]*inc-[a-z0-9-]+[^)]*\)", "", raw)
    return LESSON_RE.search(stripped)
GRAPH_MAX_AGE_DAYS = 30


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def norm(line):
    s = re.sub(r"\s+", " ", line.strip())
    return s if len(s) >= 40 and not s.startswith(("#", "|", "-", "*", "`")) else None


def scan_prose(candidates):
    seen = {}
    for path in PROSE_FILES:
        if not os.path.isfile(path):
            continue
        with open(path, errors="replace") as f:
            for no, raw in enumerate(f, 1):
                n = norm(raw)
                if n:
                    seen.setdefault(n, []).append("%s:%d" % (path, no))
                if lesson_candidate(raw):
                    candidates.append({
                        "type": "prose-lesson", "file": path, "line": no,
                        "text": raw.strip()[:90],
                        "rule": "EP-5: lessons are records, not prose — verify an incident record covers this",
                    })
    for n, locs in sorted(seen.items()):
        uniq = sorted(set(l.rsplit(":", 1)[0] for l in locs))
        if len(uniq) >= 2:
            candidates.append({
                "type": "dup-rule", "files": uniq, "text": n[:90],
                "rule": "EP-2: same rule line in %d prose homes — keep one address (SM-1), link the rest" % len(uniq),
            })


def scan_ontology(candidates):
    path = os.path.join(REPO, "ontology", "terms.json")
    if not os.path.isfile(path):
        return
    with open(path) as f:
        agg = json.load(f)
    for term in agg["data"]["terms"]:
        if term["status"] == "ambiguous":
            candidates.append({
                "type": "term-conflict", "term": term["term"],
                "homes": term["home"], "text": term["gloss"][:90],
                "rule": "EP-6: one term, one home — split senses or merge definitions",
            })


def scan_graph(candidates):
    path = os.path.join(REPO, "graph", "estate.meta.graph.json")
    if os.path.isfile(path):
        age_days = (datetime.now().timestamp() - os.path.getmtime(path)) / 86400
        if age_days > GRAPH_MAX_AGE_DAYS:
            candidates.append({
                "type": "stale-graph", "age_days": round(age_days),
                "rule": "EP-7: regenerate the meta-graph (./build.sh)",
            })


def main():
    candidates = []
    scan_prose(candidates)
    scan_ontology(candidates)
    scan_graph(candidates)
    agg = envelope("estate.registries.lint-candidates", {
        "generated_by": "lint/lint.py",
        "count": len(candidates),
        "candidates": candidates,
    })
    out = os.path.join(REPO, "lint", "candidates.json")
    tmp = out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, out)
    by_type = {}
    for c in candidates:
        by_type[c["type"]] = by_type.get(c["type"], 0) + 1
    print("lint: %d candidates — %s" % (
        len(candidates), json.dumps(by_type, sort_keys=True)))
    for c in candidates[:5]:
        loc = c.get("files") or ("%s:%s" % (c.get("file"), c.get("line"))) or c.get("term", "")
        print("  %s %s :: %s" % (c["type"], loc, c.get("text", "")[:70]))
    if len(candidates) > 5:
        print("  ... %d more in lint/candidates.json" % (len(candidates) - 5))
    return 0


if __name__ == "__main__":
    sys.exit(main())

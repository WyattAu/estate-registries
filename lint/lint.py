#!/usr/bin/env python3
"""Weekly concept-lint (EP-8): propose candidates, never extract.

Deterministic checks, each seeded by a policy rule:
  dup-rule   — identical normalized rule lines across the global
               instruction/AGENTS layer (EP-2: unmanaged repetition)
  prose-lesson — narrative lesson markers in prose files (EP-5)
  term-conflict — ontology terms marked ambiguous (EP-6)
  stale-graph — meta-graph older than 30 days (EP-7)
  const-dup   — unit-scale literals re-derived in estate src (EP-3: ≥3
               consumers → adopt units-kit; proposal only, never a
               mechanical migration)
  schema-gap  — estate.data kinds with no published JSON Schema in
               schemas/kinds/ (track E: language-neutral validation)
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

# Unit-scale literals with an estate home (units-kit) — scan uses the kit's
# own definitional spellings so the query table cannot drift from the kit.
ESTATE_TREE = os.path.expanduser("~/dev/src/github.com/WyattAu")
CONST_PATTERNS = [
    ("binary-bytes", re.compile(r"1_048_576|1_073_741_824|1024 \* 1024( \* 1024)?")),
    ("secs-per-day", re.compile(r"86_400|86400|60 \* 60 \* 24")),
    ("secs-per-year", re.compile(r"31_557_600|31_556_952|365(\.25)? \* 86400")),
]
# Forks, upstream ports, and worktree/PR-branch checkouts: their constants
# are upstream domain data, not estate re-derivations (EP-2/EP-3 scope).
CONST_EXCLUDE_RE = re.compile(r"pgrust|continuwuity|-fork|-wt$|-lru-pr$|-(testbed|upstream)$")
# Repos that DEFINE the scanned patterns (their docs cite the constants
# as definitions, not re-derivations): self-reference exclusion.
SELF_DEFINING = {"units-kit"}


def scan_constants(candidates):
    """One candidate per repo with ≥3 unit-literal sites in src .rs files.
    Proposal only (EP-8): migration is an operator-gated adoption sweep."""
    if not os.path.isdir(ESTATE_TREE):
        return
    sites = {}
    for repo in sorted(os.listdir(ESTATE_TREE)):
        if CONST_EXCLUDE_RE.search(repo) or repo in SELF_DEFINING:
            continue
        root = os.path.join(ESTATE_TREE, repo)
        if not os.path.isdir(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in (
                "target", ".git", "node_modules", "tests", "benches", "fuzz",
                ".dep_spec", "vendor", "third_party", "external", "deps",
                "crates-io", "vendored", ".venv", "venv", "site-packages",
                "virtualenvs")]
            for fn in filenames:
                if not fn.endswith(".rs"):
                    continue
                path = os.path.join(dirpath, fn)
                try:
                    with open(path, errors="replace") as f:
                        for no, line in enumerate(f, 1):
                            for kind, pat in CONST_PATTERNS:
                                if pat.search(line):
                                    sites.setdefault(repo, []).append(
                                        (path, no, kind))
                except OSError:
                    continue
    for repo, hits in sorted(sites.items()):
        if len(hits) < 3:
            continue
        kinds = sorted({k for _, _, k in hits})
        examples = ["%s:%d" % (os.path.relpath(p, ESTATE_TREE), no)
                    for p, no, _ in hits[:3]]
        candidates.append({
            "type": "const-dup", "repo": repo, "sites": len(hits),
            "kinds": kinds, "examples": examples,
            "text": "%d unit-literal sites (%s)" % (len(hits), ", ".join(kinds)),
            "rule": "EP-3: unit constants have one home (units-kit) — adoption sweep candidate, propose `units::bytes`/`units::time` spellings",
        })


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


def scan_schema_gaps(candidates):
    """Kinds present in this canon's registries but lacking a published
    schema in schemas/kinds/ -> proposal (track E)."""
    kinds_dir = os.path.join(REPO, "schemas", "kinds")
    covered = set()
    if os.path.isdir(kinds_dir):
        for fn in os.listdir(kinds_dir):
            if fn.endswith(".schema.json"):
                covered.add(fn[: -len(".schema.json")])
    registry_dir = os.path.join(REPO)
    for dirpath, _, filenames in os.walk(registry_dir):
        if any(seg in dirpath for seg in ("/schemas", "/tools", "/.git")):
            continue
        for fn in filenames:
            if not fn.endswith(".json"):
                continue
            path = os.path.join(dirpath, fn)
            try:
                with open(path) as f:
                    doc = json.load(f)
            except (OSError, json.JSONDecodeError):
                continue
            if isinstance(doc, dict) and doc.get("fmt") == "estate.data":
                kind = doc.get("kind", "")
                if kind and kind not in covered:
                    candidates.append({
                        "type": "schema-gap", "kind": kind,
                        "file": os.path.relpath(path, REPO),
                        "rule": "track E: publish a JSON Schema in schemas/kinds/%s.schema.json so non-Rust consumers can validate" % kind,
                    })
                    break  # one candidate per kind is enough


def main():
    candidates = []
    scan_prose(candidates)
    scan_ontology(candidates)
    scan_graph(candidates)
    scan_constants(candidates)
    scan_schema_gaps(candidates)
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
        if c.get("files"):
            loc = ", ".join(c["files"])
        elif c.get("repo"):
            loc = "%s (%s sites)" % (c["repo"], c.get("sites"))
        elif c.get("file"):
            loc = "%s:%s" % (c.get("file"), c.get("line"))
        else:
            loc = c.get("term", "")
        print("  %s %s :: %s" % (c["type"], loc, c.get("text", "")[:70]))
    if len(candidates) > 5:
        print("  ... %d more in lint/candidates.json" % (len(candidates) - 5))
    return 0


if __name__ == "__main__":
    sys.exit(main())

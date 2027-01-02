#!/usr/bin/env python3
"""Coverage-debt worklist generator (the 48-item sprint backlog, durable).

Derives from estate-audit offline findings (the source of truth) and
freezes the per-crate worklist so the family-by-family program has a
stable address. Regenerates on every build on hosts with the eng repo;
other hosts keep the last committed copy.

Output: worklists/coverage-debt.json (estate.data v1).
"""
import json
import os
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.expanduser("~/dev/src/github.com/WyattAu/engineering-standards")

# Family assignment by crate-name prefix (v0 heuristic; the sprint pass
# confirms per family — conc first).
# Family assignment: explicit per-crate overrides first (ADR-0043-flow
# judgment, corrected during composition sprints), prefix heuristic fallback.
FAMILY_OVERRIDES = {
    # auth
    "aead-kit": "auth", "secmem-kit": "auth", "otpauth-kit": "auth", "totp-kit": "auth",
    # conc
    "hlc-kit": "conc", "lru-policy": "conc", "obs-queue": "conc",
    "orset-kit": "conc", "rt-perf": "conc",
    # data
    "aof-kit": "data", "civil-date": "data", "analytics-kit": "data",
    "num-stats": "data", "num-timeseries": "data", "text-kit": "data",
    # money
    "amm-core": "money", "bar-store-kit": "money",
    "keymoat-cli": "money", "keymoat-daemon": "money",
    # dx
    "atomic-write-kit": "dx", "conformance-kit": "dx", "eval-kit": "dx", "llm-kit": "dx",
    # net
    "estate-http-kit": "net", "feed-server": "net",
    # research
    "factors-kit": "research", "paper-kit": "research", "sat-kit": "research",
    "estate-engine-core": "research",
}

FAMILIES = {
    "conc": ("exec", "uring", "ds-", "mpmc", "spawn", "thread", "ipc"),
    "net": ("fetch", "resilient", "http", "tcp", "proxy"),
    "data": ("sql", "tape", "json", "csv", "search", "store"),
    "dx": ("omni", "audit", "ci-", "template", "test"),
}


def family_for(crate):
    if crate in FAMILY_OVERRIDES:
        return FAMILY_OVERRIDES[crate]
    for fam, prefixes in FAMILIES.items():
        for p in prefixes:
            if crate.startswith(p):
                return fam
    return "unassigned"


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def main():
    if not os.path.isdir(ENG):
        print("mk_debt: eng repo absent — keeping last committed worklist", file=sys.stderr)
        return 0
    raw = subprocess.run(
        ["python3", ENG + "/scripts/estate-audit.py", "--offline", "--json"],
        capture_output=True, text=True)
    try:
        findings = json.loads(raw.stdout).get("findings", [])
    except json.JSONDecodeError:
        print("mk_debt: audit output unreadable — keeping last worklist", file=sys.stderr)
        return 0

    items = []
    for f in findings:
        if f.get("kind") == "debt":
            items.append({"crate": f["subject"],
                          "family": family_for(f["subject"]),
                          "note": f.get("message", "")[:120]})
    by_family = defaultdict(list)
    for it in items:
        by_family[it["family"]].append(it["crate"])

    # Tier-coverage debt (ADR-0058/ADR-0060): published crates
    # (docs/layers.md scope: crates under the WyattAu crates.io owner)
    # missing from estate-tiers.json, from the meta-graph's crate
    # inventory (generated data — no dev-tree walk). The estate-wide
    # layer gate stages these as advisories until this worklist reaches
    # zero.
    graph_path = os.path.join(REPO, "graph", "estate.meta.graph.json")
    tiers_path = os.path.join(ENG, "scripts", "estate-tiers.json")
    crates_path = os.path.join(ENG, "scripts", "estate-crates.txt")
    tier_section = None
    try:
        with open(graph_path) as fh:
            repos = json.load(fh)["data"]["repos"]
        with open(tiers_path) as fh:
            tiers = json.load(fh).get("tiers", {})
        with open(crates_path) as fh:
            published = {line.strip() for line in fh
                         if line.strip() and not line.startswith("#")}
        in_graph = {p for rec in repos.values() for p in rec.get("crates", [])}
        untiered = sorted(p for p in published if p not in tiers)
        absent = sorted(p for p in published if p not in in_graph)
        tier_section = {
            "count": len(untiered),
            "crates": untiered,
            "not_in_meta_graph": absent,
            "note": "published crates missing from estate-tiers.json (docs/layers.md scope); classify per docs/layers.md, then flip check_tiers staging (ADR-0058)",
        }
    except (OSError, KeyError, ValueError) as e:
        print("mk_debt: tier coverage inputs unreadable (%s) — tier section omitted" % e,
              file=sys.stderr)

    data = {
        "generated_by": "tools/mk_debt.py",
        "count": len(items),
        "by_family": {k: sorted(v) for k, v in sorted(by_family.items())},
        "items": sorted(items, key=lambda i: (i["family"], i["crate"])),
    }
    if tier_section is not None:
        data["tier_coverage"] = tier_section
    agg = envelope("estate.registries.debt-worklist", data)
    out = os.path.join(REPO, "worklists", "coverage-debt.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, out)
    print("debt worklist: %d crates — %s" % (
        len(items), json.dumps({k: len(v) for k, v in sorted(by_family.items())})))
    return 0


if __name__ == "__main__":
    sys.exit(main())

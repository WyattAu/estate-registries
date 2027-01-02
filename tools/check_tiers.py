#!/usr/bin/env python3
"""Estate-wide layer gate (ADR-0058, ADR-0060).

The meta-graph's estate_deps edges must never point up the stack
(docs/layers.md rule 1: layer(crate) >= max(layer(deps))), and every
*published* crate (the WyattAu crates.io owner list, docs/layers.md
scope) must have a layer. Per-repo CI already runs check-layers.py for
rust-kit callers (the `layer` job); this registry-side gate covers
every repo in the meta-graph, including repos without the workflow.

Findings classes:
  layer-direction  FAIL  an estate dep edge points to a higher layer
  tier-coverage    ADVISORY  published crate not in estate-tiers.json;
                   gates once the registration debt is worked (ADR-0058)
  edge-unresolved  ADVISORY  dep name maps to no tiered repo

Reads only generated data (graph/estate.meta.graph.json) plus the
authoritative tiers table and published-crate list — no dev-tree walk,
so the hourly sys-check stays offline and deterministic.
"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIERS = os.path.join(os.path.dirname(REPO), "engineering-standards",
                     "scripts", "estate-tiers.json")
PUBLISHED = os.path.join(os.path.dirname(REPO), "engineering-standards",
                         "scripts", "estate-crates.txt")
ORDER = {"L0": 0, "L1": 1, "L2": 2, "L3": 3}


def load_published(path=PUBLISHED):
    """Published crate names under the WyattAu crates.io owner."""
    with open(path) as f:
        return {line.strip() for line in f
                if line.strip() and not line.startswith("#")}


def evaluate(graph, tiers, published=None):
    """Pure core: (fails, advisories) from repos records + tiers table.

    `published` scopes tier coverage to the docs/layers.md universe
    (crates published under the WyattAu owner); None keeps the legacy
    repo-level coverage for callers without the list."""
    owner = {}
    for repo, rec in sorted(graph.items()):
        for pkg in rec.get("crates", []):
            owner.setdefault(pkg, repo)
    fails, advis = [], []
    for repo, rec in sorted(graph.items()):
        if rec.get("kind") != "crate":
            continue
        layer = rec.get("layer")
        pkgs = rec.get("crates", [])
        if published is not None:
            untiered = sorted(p for p in pkgs
                              if p in published and p not in tiers)
            if untiered:
                advis.append("tier-coverage: %s published crate(s) not in "
                             "estate-tiers.json: %s"
                             % (repo, ",".join(untiered)))
        elif layer is None:
            advis.append("tier-coverage: %s no tiered member (crates: %s)"
                         % (repo, ",".join(pkgs[:4]) if pkgs else "-"))
        if layer is None:
            continue
        for dep in rec.get("estate_deps", []):
            dep_repo = owner.get(dep, dep)
            dep_rec = graph.get(dep_repo, {})
            dep_layer = dep_rec.get("layer") if dep_rec.get("kind") == "crate" else None
            if dep_layer is None:
                advis.append("edge-unresolved: %s -> %s (dep unlayered)"
                             % (repo, dep))
            elif ORDER[layer] < ORDER[dep_layer]:
                fails.append("layer-direction: %s (%s) depends on %s (%s)"
                             % (repo, layer, dep_repo, dep_layer))
    return fails, advis


def main():
    graph_path = os.path.join(REPO, "graph", "estate.meta.graph.json")
    try:
        with open(graph_path) as f:
            graph = json.load(f)["data"]["repos"]
    except (OSError, KeyError, ValueError) as e:
        print("check-tiers: unreadable graph (%s) — run ./build.sh" % e,
              file=sys.stderr)
        return 2
    try:
        with open(TIERS) as f:
            tiers = json.load(f)["tiers"]
    except (OSError, KeyError, ValueError) as e:
        print("check-tiers: unreadable tiers table %s (%s)" % (TIERS, e),
              file=sys.stderr)
        return 2
    try:
        published = load_published()
    except OSError as e:
        print("check-tiers: unreadable published crate list %s (%s)"
              % (PUBLISHED, e), file=sys.stderr)
        return 2
    fails, advis = evaluate(graph, tiers, published)
    for f in fails:
        print("FAIL " + f)
    for a in advis:
        print("ADVISORY " + a)
    crate_repos = sum(1 for r in graph.values() if r.get("kind") == "crate")
    tiered = sum(1 for r in graph.values() if r.get("kind") == "crate" and r.get("layer"))
    covered = sum(1 for p in published if p in tiers)
    print("check-tiers: %d crate repos, %d tiered, %d/%d published crates "
          "layered, %d direction findings, %d advisories"
          % (crate_repos, tiered, covered, len(published), len(fails), len(advis)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

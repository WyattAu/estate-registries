#!/usr/bin/env python3
"""Estate meta-graph harvester (EP-7).

Walks ~/dev/src/github.com/WyattAu/* and classifies each repo, harvesting
estate-internal Cargo dependency edges. Output is generated data — never
hand-edited (EP-7). Consumers read the graph instead of re-deriving
estate facts.

Output: graph/estate.meta.graph.json (estate.data v1, sorted keys).
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.expanduser("~/dev/src/github.com/WyattAu")


def classify(path, name):
    if os.path.isfile(os.path.join(path, "Cargo.toml")):
        return "crate"
    if os.path.isfile(os.path.join(path, "pyproject.toml")) or \
       os.path.isfile(os.path.join(path, "setup.py")):
        return "python"
    if os.path.isfile(os.path.join(path, "package.json")):
        return "node"
    if os.path.isfile(os.path.join(path, "flake.nix")):
        return "nix"
    skills = os.path.join(path, "skills")
    if os.path.isdir(skills) and any(
            os.path.isfile(os.path.join(skills, s, "SKILL.md"))
            for s in os.listdir(skills) if os.path.isdir(os.path.join(skills, s))):
        return "canon-skills"
    readme = os.path.join(path, "README.md")
    if os.path.isfile(readme):
        try:
            with open(readme, errors="replace") as f:
                head = f.read(2048).lower()
            if "canon" in head:
                return "canon"
        except OSError:
            pass
    if os.path.isdir(os.path.join(path, "docs")):
        return "docs"
    return "other"


def cargo_estate_deps(path, crate_names):
    """Estate-internal dependency names declared in [dependencies] sections."""
    toml = os.path.join(path, "Cargo.toml")
    deps, section = set(), None
    try:
        with open(toml, errors="replace") as f:
            for line in f:
                s = line.strip()
                if s.startswith("[") and s.endswith("]"):
                    section = s[1:-1]
                    continue
                if section in ("dependencies", "workspace.dependencies") and "=" in s:
                    key = s.split("=", 1)[0].strip().strip('"')
                    if key in crate_names:
                        deps.add(key)
    except OSError:
        pass
    return sorted(deps)


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def main():
    if not os.path.isdir(ROOT):
        print("mk_graph: dev tree %s absent on this host — keeping existing graph" % ROOT,
              file=sys.stderr)
        return 0
    names = sorted(d for d in os.listdir(ROOT)
                   if os.path.isdir(os.path.join(ROOT, d)) and not d.startswith("."))
    # Worktree checkouts have `.git` as a FILE: they are checkouts of
    # registered repos, not estate repos — excluded from the inventory
    # (estate-audit's manifest is the declaration; worktrees are neither).
    names = [n for n in names
             if not os.path.isfile(os.path.join(ROOT, n, ".git"))]
    # Duplicate checkouts: origin basename != directory name means the
    # directory is a second checkout of an already-inventoried repo
    # (e.g. clawdius-maint -> clawdius). One repo, one node (EP-2).
    deduped = []
    for n in names:
        p = os.path.join(ROOT, n)
        r = subprocess.run(["git", "-C", p, "remote", "get-url", "origin"],
                           capture_output=True, text=True)
        origin = (r.stdout or "").strip()
        if origin:
            base = os.path.basename(origin).removesuffix(".git")
            if base and base != n:
                continue  # checkout of another inventoried repo
        deduped.append(n)
    names = sorted(deduped)
    crate_names = {n for n in names
                   if os.path.isfile(os.path.join(ROOT, n, "Cargo.toml"))}
    repos, edges, kinds = {}, 0, {}
    for name in names:
        path = os.path.join(ROOT, name)
        kind = classify(path, name)
        kinds[kind] = kinds.get(kind, 0) + 1
        deps = cargo_estate_deps(path, crate_names) if kind == "crate" else []
        edges += len(deps)
        repos[name] = {
            "kind": kind,
            "ci": os.path.isdir(os.path.join(path, ".github", "workflows")),
            "estate_deps": deps,
        }
    agg = envelope("estate.registries.meta-graph", {
        "generated_by": "tools/mk_graph.py",
        "root": ROOT,
        "counts": dict(sorted(kinds.items())),
        "repos": dict(sorted(repos.items())),
    })
    out = os.path.join(REPO, "graph", "estate.meta.graph.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, out)
    print("graph: %d repos, %d estate dep edges, kinds %s" % (
        len(repos), edges, json.dumps(dict(sorted(kinds.items())))))
    return 0


if __name__ == "__main__":
    sys.exit(main())

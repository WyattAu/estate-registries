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
import tomllib
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.expanduser("~/dev/src/github.com/WyattAu")
# Additional checkouts outside the github.com tree (Forgejo orgs use the
# <org>/<repo> shape). One estate, several hosts (EP-2: one repo, one node).
EXTRA_ROOTS = [os.path.expanduser("~/dev/src/forgejo.wyattau.com")]


def inventory():
    """(name, path) for every checkout dir across all roots."""
    found = []
    if os.path.isdir(ROOT):
        for name in sorted(os.listdir(ROOT)):
            path = os.path.join(ROOT, name)
            if os.path.isdir(path) and not name.startswith("."):
                found.append((name, path))
    for extra in EXTRA_ROOTS:
        if not os.path.isdir(extra):
            continue
        for org in sorted(os.listdir(extra)):
            org_path = os.path.join(extra, org)
            if not os.path.isdir(org_path) or org.startswith("."):
                continue
            for name in sorted(os.listdir(org_path)):
                path = os.path.join(org_path, name)
                if os.path.isdir(path) and not name.startswith("."):
                    found.append((name, path))
    return found


def cargo_manifest(path):
    """The Cargo manifest for this repo: at the root, or in the single
    nested workspace dir (Forgejo checkouts keep the Rust workspace one
    level down, e.g. QuestHive/QuestHive/Cargo.toml)."""
    if os.path.isfile(os.path.join(path, "Cargo.toml")):
        return os.path.join(path, "Cargo.toml")
    try:
        children = [d for d in sorted(os.listdir(path))
                    if os.path.isdir(os.path.join(path, d))
                    and os.path.isfile(os.path.join(path, d, "Cargo.toml"))]
    except OSError:
        return None
    return os.path.join(path, children[0], "Cargo.toml") if len(children) == 1 else None


def classify(path, name):
    if cargo_manifest(path):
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
    toml = cargo_manifest(path) or os.path.join(path, "Cargo.toml")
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


def load_tiers():
    """Authoritative crate layers (engineering-standards
    scripts/estate-tiers.json, the docs/layers.md projection). Absent on
    hosts without the sibling checkout: layers omitted, loudly (the
    graph stays valid; check_tiers reports the gap)."""
    path = os.path.join(ROOT, "engineering-standards",
                        "scripts", "estate-tiers.json")
    try:
        with open(path, "rb") as f:
            tiers = json.load(f).get("tiers", {})
        return tiers if isinstance(tiers, dict) else {}
    except (OSError, ValueError) as e:
        print("mk_graph: tiers table %s unreadable (%s) — no layer join"
              % (path, e), file=sys.stderr)
        return {}


def package_name(manifest):
    """The [package] name of one manifest, or None (workspaces have none)."""
    try:
        with open(manifest, "rb") as f:
            pkg = tomllib.load(f).get("package")
    except (OSError, tomllib.TOMLDecodeError):
        return None
    if isinstance(pkg, dict) and pkg.get("name"):
        return str(pkg["name"])
    return None


# Member dirs that carry auxiliary crates (fuzz targets, task runners,
# test scratch) rather than estate packages — never tiered, never part
# of the layer join.
NON_ESTATE_MEMBERS = {"fuzz", "spikes", "xtask", "examples", "tests",
                      "benches", "target"}


def package_names(path):
    """Estate package names declared by this repo: the root manifest's
    [package] (single-crate shape) plus one-level member manifests
    (crates/*/*), plus the single nested workspace dir (Forgejo shape)."""
    names = set()
    root = os.path.join(path, "Cargo.toml")
    n = package_name(root) if os.path.isfile(root) else None
    if n:
        names.add(n)
    try:
        for entry in sorted(os.listdir(path)):
            if entry in NON_ESTATE_MEMBERS or entry.startswith("."):
                continue
            m = os.path.join(path, entry, "Cargo.toml")
            if os.path.isfile(m):
                n = package_name(m)
                if n:
                    names.add(n)
    except OSError:
        pass
    nested = cargo_manifest(path)
    if nested and nested != root:
        n = package_name(nested)
        if n:
            names.add(n)
    return sorted(names)


LAYER_ORDER = ["L0", "L1", "L2", "L3"]


def crate_layer(pkgs, tiers):
    """Ceiling layer over this repo's tiered members (docs/layers.md
    rule 1), or None when no member is tiered."""
    tiered = [t for t in (tiers.get(p) for p in pkgs)
              if t in LAYER_ORDER]
    return max(tiered, key=LAYER_ORDER.index) if tiered else None


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def main():
    if not os.path.isdir(ROOT):
        print("mk_graph: dev tree %s absent on this host — keeping existing graph" % ROOT,
              file=sys.stderr)
        return 0
    by_name = {}
    for name, path in inventory():
        # Worktree checkouts have `.git` as a FILE: they are checkouts of
        # registered repos, not estate repos — excluded from the inventory
        # (estate-audit's manifest is the declaration; worktrees are neither).
        if os.path.isfile(os.path.join(path, ".git")):
            continue
        if name in by_name:
            print("mk_graph: %s exists in two roots (%s, %s) — keeping the first"
                  % (name, by_name[name], path), file=sys.stderr)
            continue
        by_name[name] = path
    names = sorted(by_name)
    # Duplicate checkouts: origin basename != directory name means the
    # directory is a second checkout of an already-inventoried repo
    # (e.g. clawdius-maint -> clawdius). One repo, one node (EP-2).
    deduped = []
    for n in names:
        p = by_name[n]
        r = subprocess.run(["git", "-C", p, "remote", "get-url", "origin"],
                           capture_output=True, text=True)
        origin = (r.stdout or "").strip()
        if origin:
            base = os.path.basename(origin).removesuffix(".git")
            if base and base != n:
                continue  # checkout of another inventoried repo
        deduped.append(n)
    names = sorted(deduped)
    crate_names = {n for n in names if cargo_manifest(by_name[n])}
    tiers = load_tiers()
    repos, edges, kinds = {}, 0, {}
    for name in names:
        path = by_name[name]
        kind = classify(path, name)
        kinds[kind] = kinds.get(kind, 0) + 1
        deps = cargo_estate_deps(path, crate_names) if kind == "crate" else []
        edges += len(deps)
        rec = {
            "kind": kind,
            "ci": os.path.isdir(os.path.join(path, ".github", "workflows"))
            or os.path.isdir(os.path.join(path, ".forgejo", "workflows")),
            "estate_deps": deps,
        }
        if kind == "crate":
            pkgs = package_names(path)
            rec["crates"] = pkgs
            layer = crate_layer(pkgs, tiers)
            if layer:
                rec["layer"] = layer
        repos[name] = rec
    agg = envelope("estate.registries.meta-graph", {
        "generated_by": "tools/mk_graph.py",
        "root": ROOT,
        "extra_roots": EXTRA_ROOTS,
        "counts": dict(sorted(kinds.items())),
        "repos": dict(sorted(repos.items())),
    })
    # Documentation index summary (estate.docs.index, generated by
    # tools/mk_docs.py which runs before this): the graph carries doc
    # counts so consumers do not re-derive them.
    docs_path = os.path.join(REPO, "docs", "index.json")
    if os.path.isfile(docs_path):
        with open(docs_path) as fh:
            entries = json.load(fh).get("data", {}).get("docs", [])
        by_kind, by_status = {}, {}
        for e in entries:
            by_kind[e["kind"]] = by_kind.get(e["kind"], 0) + 1
            by_status[e["status"]] = by_status.get(e["status"], 0) + 1
        agg["data"]["docs"] = {
            "count": len(entries),
            "by_kind": dict(sorted(by_kind.items())),
            "by_status": dict(sorted(by_status.items())),
        }
    out = os.path.join(REPO, "graph", "estate.meta.graph.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, out)
    layered = sum(1 for r in repos.values() if r.get("layer"))
    print("graph: %d repos, %d estate dep edges, kinds %s, layered %d" % (
        len(repos), edges, json.dumps(dict(sorted(kinds.items()))), layered))
    return 0


if __name__ == "__main__":
    sys.exit(main())

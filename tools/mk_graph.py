#!/usr/bin/env python3
"""Estate meta-graph harvester (EP-7).

Walks ~/dev/src/github.com/WyattAu/* and classifies each repo, harvesting
estate-internal Cargo dependency edges. Output is generated data — never
hand-edited (EP-7). Consumers read the graph instead of re-deriving
estate facts.

Output: graph/estate.meta.graph.json (estate.data v1, sorted keys).
"""
import glob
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


def _estate_deps_in_manifest(manifest, crate_names):
    """Estate-internal dependency names in one manifest: normal and
    build dependencies (docs/layers.md rule 3: dev-dependencies are
    exempt), including target-scoped tables.

    [workspace.dependencies] is a declaration table, not an edge: a key
    there counts only through the member manifest that references it
    (`dep.workspace = true`) in a runtime/build dependency table, which
    this function sees directly. A workspace entry used only by
    dev-dependencies is therefore exempt."""
    try:
        with open(manifest, "rb") as f:
            data = tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError):
        return set()
    deps = set()
    tables = [data.get("dependencies"), data.get("build-dependencies")]
    for target in (data.get("target") or {}).values():
        if isinstance(target, dict):
            tables.append(target.get("dependencies"))
            tables.append(target.get("build-dependencies"))
    for table in tables:
        if isinstance(table, dict):
            deps.update(k for k in table if k in crate_names)
    return deps


def cargo_estate_deps(path, crate_names):
    """Estate-internal dependency names across the repo's manifests
    (root/nested workspace manifest + resolved workspace members +
    one-level child manifests)."""
    deps = set()
    for manifest in repo_manifests(path):
        deps |= _estate_deps_in_manifest(manifest, crate_names)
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


def load_published():
    """Published estate crate names (engineering-standards
    scripts/estate-crates.txt, the docs/layers.md estate-internal list)."""
    path = os.path.join(ROOT, "engineering-standards",
                        "scripts", "estate-crates.txt")
    try:
        with open(path) as f:
            return {line.strip() for line in f
                    if line.strip() and not line.startswith("#")}
    except OSError as e:
        print("mk_graph: published crate list %s unreadable (%s)"
              % (path, e), file=sys.stderr)
        return set()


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


def _workspace_table(manifest):
    """The [workspace] table of one manifest, or {}."""
    try:
        with open(manifest, "rb") as f:
            data = tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError):
        return {}
    ws = data.get("workspace") or {}
    return ws if isinstance(ws, dict) else {}


def _workspace_excludes(manifest):
    """Realpaths excluded by [workspace].exclude of one manifest."""
    ws = _workspace_table(manifest)
    base = os.path.dirname(manifest)
    excluded = set()
    for pattern in ws.get("exclude") or []:
        if isinstance(pattern, str):
            for p in glob.glob(os.path.join(base, pattern)):
                excluded.add(os.path.realpath(p))
    return excluded


def _workspace_member_manifests(manifest):
    """Member manifests declared by [workspace].members of `manifest`
    (globs allowed, [workspace].exclude honoured, auxiliary member dirs
    skipped)."""
    ws = _workspace_table(manifest)
    if not ws:
        return []
    base = os.path.dirname(manifest)
    excluded = _workspace_excludes(manifest)
    out = []
    for pattern in ws.get("members") or []:
        if not isinstance(pattern, str):
            continue
        for member in sorted(glob.glob(os.path.join(base, pattern))):
            if not os.path.isdir(member) or os.path.realpath(member) in excluded:
                continue
            rel = os.path.relpath(member, base).split(os.sep)
            if any(part in NON_ESTATE_MEMBERS for part in rel):
                continue
            m = os.path.join(member, "Cargo.toml")
            if os.path.isfile(m):
                out.append(m)
    return out


def repo_manifests(path):
    """Manifests that carry this repo's packages and dependency edges:
    the root (or single nested Forgejo) manifest, its resolved
    [workspace].members, and one-level child manifests outside
    auxiliary dirs."""
    found = []

    def add(m):
        if m and m not in found:
            found.append(m)

    root = os.path.join(path, "Cargo.toml")
    if os.path.isfile(root):
        add(root)
    nested = cargo_manifest(path)
    if nested and nested != root:
        add(nested)
    for base in list(found):
        for m in _workspace_member_manifests(base):
            add(m)
    try:
        for entry in sorted(os.listdir(path)):
            if entry in NON_ESTATE_MEMBERS or entry.startswith("."):
                continue
            m = os.path.join(path, entry, "Cargo.toml")
            if os.path.isfile(m):
                add(m)
    except OSError:
        pass
    # Nested path crates (crates/<name>) even when not declared as
    # workspace members (e.g. a proc-macro companion referenced by path);
    # [workspace].exclude still wins.
    bases = [path]
    if nested and nested != root:
        bases.append(os.path.dirname(nested))
    excluded = set()
    for base in bases:
        root_manifest = os.path.join(base, "Cargo.toml")
        if os.path.isfile(root_manifest):
            excluded |= _workspace_excludes(root_manifest)
    for base in bases:
        for m in sorted(glob.glob(os.path.join(base, "crates", "*", "Cargo.toml"))):
            member_dir = os.path.dirname(m)
            member = os.path.basename(member_dir)
            if member in NON_ESTATE_MEMBERS:
                continue
            if os.path.realpath(member_dir) in excluded:
                continue
            add(m)
    return found


def package_names(path):
    """Estate package names declared by this repo: the root manifest's
    [package] (single-crate shape), resolved [workspace].members
    (crates/<name>, globs, the nested Forgejo workspace), and one-level
    member manifests."""
    names = set()
    for manifest in repo_manifests(path):
        n = package_name(manifest)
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
    tiers = load_tiers()
    estate_names = set(tiers) | load_published()
    if estate_names:
        crate_names = estate_names
    else:
        # No sibling engineering-standards checkout: fall back to every
        # package name in the dev tree (no layer join either, loudly).
        crate_names = set()
        for n in names:
            if cargo_manifest(by_name[n]):
                crate_names.update(package_names(by_name[n]))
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

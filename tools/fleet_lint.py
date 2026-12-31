#!/usr/bin/env python3
"""Fleet-wide lint/sweep censuses over ~/dev/src/github.com/WyattAu.

Read-only sweeps (EP-7 meta-graph, EP-3 consumer evidence); proposals
only, never extraction (EP-8). Reports are estate.data v1 envelopes in
~/estate-expansion/reports/<name>.json — atomic writes, sorted keys.

Subcommands (each bounded well under 120s; stdlib only, no subprocess):
  estate-data        *.json outside skip dirs missing fmt/ver/kind
  stale              *.bak/.stale/.old/.orig + loose root files >90d
  meta-lint          disk repos vs graph .data.repos + orphan skills
  consumers          estate crate -> consumer repos (Cargo.toml edges)
  verification-gap   pub items vs has-tests, top-30 uncovered repos
  deps               mutable git deps, duplicated (crate,version)
  money-float        f64/f32 sites in money-adjacent repos
  scripts            *.sh + *.py census
  sqlite             *.db/*.sqlite* census
  all                run every census (one shared tree walk)
  verify             validate envelopes of fleet.lint.* reports

Dev-tree flap (inc-btrfs-flap): every stat/read is exception-guarded;
vanished files are skipped and counted, never fatal.
"""
import fnmatch
import json
import os
import re
import sys
import time
import tomllib
from datetime import datetime, timezone

ESTATE_TREE = os.path.expanduser("~/dev/src/github.com/WyattAu")
REPORTS_DIR = os.path.expanduser("~/estate-expansion/reports")
GRAPH_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "graph", "estate.meta.graph.json")
SKILLS_DIR = os.path.expanduser("~/.agents/skills")

# Mandated skips + upstream/vendored noise dirs (mirrors lint.py's
# constant-scan exclusions: vendored upstream data is not estate code).
SKIP_DIRS = {
    "target", "node_modules", ".git", "dist", ".clawdius",
    "vendor", "third_party", ".dep_spec", "crates-io",
    ".venv", "venv", "site-packages", "__pycache__", "dist-newstyle",
}
STALE_EXTS = (".bak", ".stale", ".old", ".orig")
SANCTIONED_STALE = "estate.yml.stale-2026-11-01.bak"  # documented archival
JSON_WL_EXACT = {
    "package.json", "package-lock.json", "npm-shrinkwrap.json",
    "jsconfig.json", "renovate.json", "renovate.json5",
    ".renovaterc", ".renovaterc.json", "deno.json", "deno.jsonc",
    "biome.json", "biome.jsonc",
}
JSON_WL_PREFIX = ("deno", "biome", "bun", "renovate")
MONEY_REPO_RE = re.compile(r"ledger|pay|money|amm|billing|invoice|double-?entry", re.I)
PUB_RE = re.compile(r"^\s*pub\s+(fn|struct|enum|trait|mod)\b", re.M)
MONEY_RE = re.compile(r"\bf(?:64|32)\b")
ROOT_STALE_DAYS = 90
BIG_JSON = 10 * 1024 * 1024


def now_rfc3339():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def rel(p):
    return os.path.relpath(p, ESTATE_TREE)


def write_report(name, data):
    payload = {
        "fmt": "estate.data", "ver": 1,
        "kind": "fleet.lint." + name,
        "updated_at": now_rfc3339(), "data": data,
    }
    os.makedirs(REPORTS_DIR, exist_ok=True)
    path = os.path.join(REPORTS_DIR, name + ".json")
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(payload, f, indent=1, sort_keys=True)
    os.replace(tmp, path)
    return path


def is_whitelisted_json(fn):
    if fn in JSON_WL_EXACT or fn.endswith(".map") or fn.endswith(".arb"):
        return True
    if fnmatch.fnmatch(fn, "tsconfig*.json"):
        return True
    return fn.endswith(".json") and fn.startswith(JSON_WL_PREFIX)


def walk_index():
    """One pass over the estate tree, classified by category."""
    idx = {
        "json": [], "json_wl": 0, "cargo": [], "rs_by_repo": {},
        "tests_dirs": set(), "stale": [], "root_loose": [], "sqlite": [],
        "scripts": {}, "flap_skipped": 0,
    }
    for dirpath, dirnames, filenames in os.walk(
            ESTATE_TREE, topdown=True, onerror=lambda e: None):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        r = os.path.relpath(dirpath, ESTATE_TREE)
        repo = None if r == "." else r.split(os.sep)[0]
        if repo and dirpath.split(os.sep)[-1] == "tests":
            idx["tests_dirs"].add(repo)
        for fn in sorted(filenames):
            p = os.path.join(dirpath, fn)
            low = fn.lower()
            if repo is None:  # loose file in tree root
                try:
                    age = (time.time() - os.path.getmtime(p)) / 86400
                    if age > ROOT_STALE_DAYS:
                        idx["root_loose"].append(fn)
                except OSError:
                    idx["flap_skipped"] += 1
            if low.endswith(".json"):
                if is_whitelisted_json(fn):
                    idx["json_wl"] += 1
                else:
                    idx["json"].append(p)
            elif fn == "Cargo.toml":
                idx["cargo"].append(p)
            elif low.endswith(".rs") and repo:
                if "src" in r.split(os.sep):
                    lst = idx["rs_by_repo"].setdefault(repo, [])
                    if len(lst) < 1200:
                        lst.append(p)
            elif low.endswith(STALE_EXTS):  # anywhere, incl. tree root
                idx["stale"].append(p)
            elif low.endswith((".db", ".sqlite", ".sqlite2", ".sqlite3")):
                idx["sqlite"].append(p)
            elif low.endswith((".sh", ".py")) and repo:
                idx["scripts"][repo] = idx["scripts"].get(repo, 0) + 1
    return idx


# --- 1. estate-data ------------------------------------------------------

def estate_data(idx):
    missing, unparseable, skipped_large = [], 0, 0
    for p in idx["json"]:
        try:
            if os.path.getsize(p) > BIG_JSON:
                skipped_large += 1
                continue
            with open(p, "rb") as f:
                obj = json.load(f)
            if not isinstance(obj, dict) or any(
                    k not in obj for k in ("fmt", "ver", "kind")):
                missing.append(rel(p))
        except (OSError, ValueError):
            unparseable += 1
            if len(missing) < 400:
                missing.append(rel(p))
    data = {
        "scanned_non_whitelist": len(idx["json"]),
        "whitelisted": idx["json_wl"],
        "missing_envelope": len(missing),
        "unparseable_or_vanished": unparseable,
        "skipped_large": skipped_large,
        "paths": sorted(missing)[:200],
    }
    return "estate-data", data


# --- 2. stale ------------------------------------------------------------

def stale(idx):
    sanctioned, findings = [], []
    for p in idx["stale"]:
        (sanctioned if os.path.basename(p) == SANCTIONED_STALE
         else findings).append(rel(p))
    data = {
        "stale_ext_count": len(findings),
        "root_loose_over_90d_count": len(idx["root_loose"]),
        "root_loose": sorted(idx["root_loose"]),
        "findings": sorted(findings)[:200],
        "sanctioned": sorted(sanctioned),
    }
    return "stale", data


# --- 3. meta-lint --------------------------------------------------------

def meta_lint(idx):
    with open(GRAPH_PATH, "rb") as f:
        graph_repos = set(json.load(f)["data"]["repos"])
    disk = {d for d in os.listdir(ESTATE_TREE)
            if os.path.isdir(os.path.join(ESTATE_TREE, d))}

    def norm(s):
        return s.lower().replace("_", "-")
    unmatched_skills = []
    if os.path.isdir(SKILLS_DIR):
        for s in sorted(os.listdir(SKILLS_DIR)):
            n = norm(s)
            if not any(n == norm(r) or n.startswith(norm(r)) or
                       norm(r).startswith(n) for r in disk):
                unmatched_skills.append(s)
    data = {
        "graph_repos": len(graph_repos),
        "disk_repos": len(disk),
        "missing_on_disk": sorted(graph_repos - disk),
        "missing_in_graph": sorted(disk - graph_repos),
        "unmatched_skills": unmatched_skills,
    }
    return "meta-lint", data


# --- 4. consumers --------------------------------------------------------

DEP_TABLES = ("dependencies", "dev-dependencies", "workspace.dependencies")


def dep_value_version(v):
    return v.get("version") if isinstance(v, dict) else v


def consumers(idx):
    estate_crates, edges = {}, {}
    file_deps, total_deps, name_versions = [], set(), {}
    for p in idx["cargo"]:
        try:
            with open(p, "rb") as f:
                t = tomllib.load(f)
        except (OSError, tomllib.TOMLDecodeError):
            continue
        repo = rel(p).split(os.sep)[0]
        name = t.get("package", {}).get("name")
        if name:
            estate_crates.setdefault(name, repo)
        local = []
        for tbl_name in DEP_TABLES:
            for dep, v in (t.get(tbl_name) or {}).items():
                if tbl_name != "workspace.dependencies":
                    total_deps.add(dep)
                    ver = dep_value_version(v)
                    if ver:
                        name_versions[(dep, str(ver))] = \
                            name_versions.get((dep, str(ver)), 0) + 1
                local.append((dep, repo))
        file_deps.append(local)
    for local in file_deps:  # resolve after all crate names are known
        for dep, repo in local:
            if dep in estate_crates and estate_crates[dep] != repo:
                edges.setdefault(dep, set()).add(repo)
    ranked = sorted(((c, sorted(rs)) for c, rs in edges.items()),
                    key=lambda kv: (-len(kv[1]), kv[0]))
    top50 = [{"crate": c, "consumers": len(rs), "repos": rs[:25]}
             for c, rs in ranked[:50]]
    ge3 = [{"crate": c, "consumers": len(rs), "repos": rs[:15]}
           for c, rs in ranked if len(rs) >= 3][:200]
    dup = sorted(name_versions.items(), key=lambda kv: (-kv[1], kv[0]))[:20]
    data = {
        "estate_crates": len(estate_crates),
        "distinct_dep_names": len(total_deps),
        "edges": sum(len(rs) for rs in edges.values()),
        "top50": top50,
        "consumers_ge3": ge3,
        "duplicated_top20": [{"dep": d, "version": v, "declarations": n}
                             for (d, v), n in dup],
    }
    return "consumers", data


# --- 5. verification-gap -------------------------------------------------

def verification_gap(idx):
    start = time.time()
    gaps, capped, skipped_repos = [], [], 0
    for repo in sorted(idx["rs_by_repo"]):
        files = idx["rs_by_repo"][repo]
        pub, has_tests = 0, repo in idx["tests_dirs"]
        for i, p in enumerate(files[:800]):
            if len(files) > 800 and i == 799:
                capped.append(repo)
            try:
                with open(p, encoding="utf-8", errors="replace") as f:
                    txt = f.read()
            except OSError:
                idx["flap_skipped"] += 1
                continue
            pub += len(PUB_RE.findall(txt))
            if i < 300 and not has_tests and "#[cfg(test)]" in txt:
                has_tests = True
        if not has_tests and pub:
            gaps.append({"repo": repo, "pub_items": pub,
                         "files_scanned": min(len(files), 800)})
        if time.time() - start > 100:
            skipped_repos = len(idx["rs_by_repo"]) - len(
                {g["repo"] for g in gaps} | {r for r in idx["rs_by_repo"]
                                             if r in idx["tests_dirs"]})
            break
    gaps.sort(key=lambda g: (-g["pub_items"], g["repo"]))
    data = {
        "repos_with_src_rs": len(idx["rs_by_repo"]),
        "time_skipped_repos": max(0, skipped_repos),
        "read_capped_repos": sorted(set(capped))[:50],
        "gaps_top30": gaps[:30],
    }
    return "verification-gap", data


# --- 6. deps -------------------------------------------------------------

def mutable_ref(v):
    """True when a git dependency pins nothing durable."""
    if isinstance(v, str):
        if "git+" not in v:
            return None
        query = v.split("?", 1)[1] if "?" in v else ""
        if "branch=" in query:
            return "branch"
        return "no-tag-or-rev" if not ("tag=" in query or "rev=" in query) else None
    if isinstance(v, dict) and "git" in v:
        if "branch" in v:
            return "branch"
        return "no-tag-or-rev" if "tag" not in v and "rev" not in v else None
    return None


def deps(idx):
    mutable, name_versions, names = [], {}, set()
    for p in idx["cargo"]:
        try:
            with open(p, "rb") as f:
                t = tomllib.load(f)
        except (OSError, tomllib.TOMLDecodeError):
            continue
        repo = rel(p).split(os.sep)[0]
        for tbl in ("dependencies", "dev-dependencies"):
            for dep, v in (t.get(tbl) or {}).items():
                names.add(dep)
                ver = dep_value_version(v)
                if ver:
                    name_versions[(dep, str(ver))] = \
                        name_versions.get((dep, str(ver)), 0) + 1
                why = mutable_ref(v)
                if why:
                    mutable.append({"repo": repo, "dep": dep, "why": why})
    dup = sorted(name_versions.items(), key=lambda kv: (-kv[1], kv[0]))[:20]
    data = {
        "cargo_tomls": len(idx["cargo"]),
        "distinct_dep_names": len(names),
        "mutable_git_count": len(mutable),
        "mutable_git": mutable[:200],
        "duplicated_top20": [{"dep": d, "version": v, "declarations": n}
                             for (d, v), n in dup],
    }
    return "deps", data


# --- 7. money-float ------------------------------------------------------

def money_float(idx):
    sites, files_scanned = [], 0
    matched = sorted(r for r in idx["rs_by_repo"] if MONEY_REPO_RE.search(r))
    for repo in matched:
        for p in idx["rs_by_repo"][repo][:100]:
            files_scanned += 1
            if len(sites) >= 50:
                continue
            try:
                with open(p, encoding="utf-8", errors="replace") as f:
                    for ln, line in enumerate(f, 1):
                        if MONEY_RE.search(line):
                            sites.append({"repo": repo, "file": rel(p),
                                          "line": ln,
                                          "snippet": line.strip()[:100]})
                            if len(sites) >= 50:
                                break
            except OSError:
                idx["flap_skipped"] += 1
    data = {
        "repos_matched": matched,
        "files_scanned_cap100_per_repo": files_scanned,
        "sites_total_capped": len(sites),
        "sites": sites[:50],
    }
    return "money-float", data


# --- 8. scripts ----------------------------------------------------------

def scripts(idx):
    per_repo = idx["scripts"]
    top = sorted(per_repo.items(), key=lambda kv: (-kv[1], kv[0]))[:20]
    data = {
        "total": sum(per_repo.values()),
        "repos_with_scripts": len(per_repo),
        "top20": [{"repo": r, "count": c} for r, c in top],
    }
    return "scripts", data


# --- 9. sqlite -----------------------------------------------------------

def sqlite(idx):
    data = {
        "total": len(idx["sqlite"]),
        "paths": sorted(rel(p) for p in idx["sqlite"])[:30],
    }
    return "sqlite", data


SUBCOMMANDS = {
    "estate-data": estate_data,
    "stale": stale,
    "meta-lint": meta_lint,
    "consumers": consumers,
    "verification-gap": verification_gap,
    "deps": deps,
    "money-float": money_float,
    "scripts": scripts,
    "sqlite": sqlite,
}


def verify():
    ok = True
    for fn in sorted(os.listdir(REPORTS_DIR)):
        if not fn.endswith(".json"):
            continue
        p = os.path.join(REPORTS_DIR, fn)
        try:
            with open(p, "rb") as f:
                obj = json.load(f)
            assert obj.get("fmt") == "estate.data" and obj.get("ver") == 1
            assert str(obj.get("kind", "")).startswith("fleet.lint.")
            assert obj.get("updated_at") and isinstance(obj.get("data"), dict)
            print(f"PASS {fn} kind={obj['kind']} ts={obj['updated_at']}")
        except Exception as e:  # noqa: BLE001 — verify reports, never raise
            ok = False
            print(f"FAIL {fn}: {e}")
    return 0 if ok else 1


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "all"
    if cmd == "verify":
        return verify()
    names = list(SUBCOMMANDS) if cmd == "all" else [cmd]
    if cmd not in SUBCOMMANDS and cmd != "all":
        print(f"unknown subcommand: {cmd}", file=sys.stderr)
        return 2
    idx = walk_index()
    print(f"walk: {len(idx['json'])} json (+{idx['json_wl']} whitelisted), "
          f"{len(idx['cargo'])} Cargo.toml, {len(idx['rs_by_repo'])} rs repos, "
          f"{idx['flap_skipped']} flap-skipped")
    for name in names:
        t0 = time.time()
        name, data = SUBCOMMANDS[name](idx)
        path = write_report(name, data)
        print(f"{name}: wrote {path} ({time.time() - t0:.1f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

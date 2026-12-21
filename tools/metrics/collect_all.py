"""Merge the pilot families into one snapshot envelope.

Usage:
  collect_all.py --repo PATH --slug OWNER/REPO
                 [--crates-file J] [--runs-file J] [--audit-file J]
                 [--now ISO] [-o OUT]

Each family is collected by its own collector module; this script only
merges and flattens them into metric rows. A failing family degrades to
status "error" in its own envelope and never blanks the others.
"""

from __future__ import annotations

import argparse
import json
import subprocess

import collect_cargo
import collect_ci
import collect_security
import estate_metrics as em


def git_commit(repo: str) -> str:
    return subprocess.run(
        ["git", "-C", repo, "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()


def metric_rows(families: dict) -> list[dict]:
    rows = []
    cargo = families.get("cargo", {}).get("data", {})
    if cargo.get("status") == "ok":
        src = cargo.get("source", "crates.io")
        rows.append(em.metric("cargo.version.published", cargo.get("version_published") or "none", "text", "measured", src))
        rows.append(em.metric("cargo.downloads", cargo.get("downloads", 0), "count", "measured", src))
        rows.append(em.metric("workspace.crate_count", cargo.get("workspace_crates", 0), "count", "measured", "cargo metadata"))
    ci = families.get("ci", {}).get("data", {})
    if ci.get("status") == "ok" and ci.get("pass_rate") is not None:
        rows.append(em.metric("ci.pass_rate.30d", ci["pass_rate"], "ratio", "measured", ci.get("source", "gh actions")))
        rows.append(em.metric("ci.runs_completed.30d", ci.get("runs_completed", 0), "count", "measured", ci.get("source", "gh actions")))
    sec = families.get("security", {}).get("data", {})
    if sec.get("status") == "ok":
        rows.append(em.metric("security.advisories.open", sec.get("advisories_open", 0), "count", "measured", "cargo audit"))
    return rows


def collect_all(args) -> dict:
    families = {}
    families["cargo"] = collect_cargo.collect(
        args.repo, _load(args.crates_file), args.now
    )
    runs = _load(args.runs_file) if args.runs_file else collect_ci.gh_runs(args.slug)
    families["ci"] = collect_ci.collect(args.slug, runs, 30, args.now)
    audit = _load(args.audit_file) if args.audit_file else collect_security.run_audit(args.repo)
    families["security"] = collect_security.collect(args.repo, audit, args.now)
    data = {
        "repo": args.repo.rstrip("/").rsplit("/", 1)[-1],
        "repo_slug": args.slug,
        "commit": git_commit(args.repo),
        "collected_at": em.now_iso(args.now),
        "families": families,
        "metrics": metric_rows(families),
    }
    return em.envelope("snapshot", data, args.now)


def _load(path: str | None):
    if not path:
        return None
    with open(path) as fh:
        return json.load(fh)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--crates-file")
    ap.add_argument("--runs-file")
    ap.add_argument("--audit-file")
    ap.add_argument("--now")
    ap.add_argument("-o", "--out", default="-")
    args = ap.parse_args()
    env = collect_all(args)
    if args.out == "-":
        print(em.dumps(env), end="")
    else:
        em.write(args.out, env)


if __name__ == "__main__":
    main()

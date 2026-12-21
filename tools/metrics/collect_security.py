"""Security collector: open advisories from cargo audit.

Usage:
  collect_security.py --repo PATH [--audit-file JSON] [--now ISO] [-o OUT]

--audit-file replays recorded `cargo audit --json` output (fixture
tests). Without it the collector runs cargo audit in the repo. Note:
cargo audit exits non-zero when advisories exist; the JSON on stdout is
parsed regardless of exit code.
"""

from __future__ import annotations

import argparse
import json
import subprocess

import estate_metrics as em


def run_audit(repo: str) -> dict:
    proc = subprocess.run(
        ["cargo", "audit", "--json"], cwd=repo, capture_output=True, text=True
    )
    return json.loads(proc.stdout or "{}")


def collect(repo: str, audit: dict, at: str | None = None) -> dict:
    vulns = (audit.get("vulnerabilities") or {}).get("list") or []
    advisories = [
        {
            "id": (v.get("advisory") or {}).get("id", ""),
            "package": (v.get("package") or {}).get("name", ""),
            "title": ((v.get("advisory") or {}).get("title") or "")[:160],
        }
        for v in vulns
    ]
    data = {
        "status": "ok",
        "advisories_open": len(advisories),
        "advisories": advisories,
        "source": f"cargo audit ({repo.rsplit('/', 1)[-1]})",
    }
    return em.envelope("security", data, at)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--audit-file")
    ap.add_argument("--now")
    ap.add_argument("-o", "--out", default="-")
    args = ap.parse_args()
    if args.audit_file:
        with open(args.audit_file) as fh:
            audit = json.load(fh)
    else:
        audit = run_audit(args.repo)
    env = collect(args.repo, audit, args.now)
    if args.out == "-":
        print(em.dumps(env), end="")
    else:
        em.write(args.out, env)


if __name__ == "__main__":
    main()

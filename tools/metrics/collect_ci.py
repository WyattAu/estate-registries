"""CI collector: pass rate over a window plus the last failure.

Usage:
  collect_ci.py --slug OWNER/REPO [--runs-file JSON] [--window-days 30]
                [--now ISO] [-o OUT]

--runs-file replays a recorded `gh run list --json` array (fixture
tests). Without it the collector shells out to the gh CLI.
"""

from __future__ import annotations

import argparse
import datetime
import json
import subprocess

import estate_metrics as em


def gh_runs(slug: str, limit: int = 60) -> list[dict]:
    out = subprocess.run(
        [
            "gh",
            "run",
            "list",
            "--repo",
            slug,
            "--limit",
            str(limit),
            "--json",
            "workflowName,conclusion,createdAt",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return json.loads(out)


def collect(
    slug: str, runs: list[dict], window_days: int = 30, at: str | None = None
) -> dict:
    now = datetime.datetime.fromisoformat(em.now_iso(at).replace("Z", "+00:00"))
    cutoff = now - datetime.timedelta(days=window_days)
    done = []
    for r in runs:
        if r.get("conclusion") in (None, "", "in_progress", "queued"):
            continue
        created = datetime.datetime.fromisoformat(r["createdAt"].replace("Z", "+00:00"))
        if created >= cutoff:
            done.append((created, r))
    done.sort(key=lambda x: x[0], reverse=True)
    total = len(done)
    success = sum(1 for _, r in done if r["conclusion"] == "success")
    last_failure = next(
        (
            {"workflow": r.get("workflowName", ""), "at": r["createdAt"][:19] + "Z"}
            for _, r in done
            if r["conclusion"] == "failure"
        ),
        None,
    )
    data = {
        "status": "ok",
        "repo": slug,
        "window_days": window_days,
        "runs_completed": total,
        "runs_success": success,
        "pass_rate": round(success / total, 3) if total else None,
        "last_failure": last_failure,
        "source": f"https://github.com/{slug}/actions",
    }
    return em.envelope("ci", data, at)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--runs-file")
    ap.add_argument("--window-days", type=int, default=30)
    ap.add_argument("--now")
    ap.add_argument("-o", "--out", default="-")
    args = ap.parse_args()
    if args.runs_file:
        with open(args.runs_file) as fh:
            runs = json.load(fh)
    else:
        runs = gh_runs(args.slug)
    env = collect(args.slug, runs, args.window_days, args.now)
    if args.out == "-":
        print(em.dumps(env), end="")
    else:
        em.write(args.out, env)


if __name__ == "__main__":
    main()

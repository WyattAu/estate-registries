"""Cargo/crates.io collector: local crate version, published version,
downloads, workspace crate count.

Usage:
  collect_cargo.py --repo PATH [--crates-file JSON] [--now ISO] [-o OUT]

--crates-file replays a recorded crates.io API response (fixture tests).
Without it the collector queries https://crates.io/api/v1/crates/<name>.
"""

from __future__ import annotations

import argparse
import glob
import os
import json
import tomllib
import urllib.request

import estate_metrics as em

UA = "estate-metrics/0.1 (https://wyattau.com)"


def workspace_crates(repo: str) -> int:
    with open(f"{repo}/Cargo.toml", "rb") as fh:
        doc = tomllib.load(fh)
    members = doc.get("workspace", {}).get("members")
    if not members:
        return 1
    count = 0
    for pattern in members:
        for path in glob.glob(f"{repo}/{pattern}"):
            if os.path.isdir(path) and os.path.exists(f"{path}/Cargo.toml"):
                count += 1
    return count or 1


def fetch_crates(name: str) -> dict:
    req = urllib.request.Request(
        f"https://crates.io/api/v1/crates/{name}", headers={"User-Agent": UA}
    )
    with urllib.request.urlopen(req, timeout=20) as res:  # noqa: S310 - fixed https URL
        return json.load(res)


def collect(repo: str, crates: dict | None = None, at: str | None = None) -> dict:
    with open(f"{repo}/Cargo.toml", "rb") as fh:
        doc = tomllib.load(fh)
    pkg = doc.get("package", {})
    ws = doc.get("workspace", {}).get("package", {})
    # workspace roots may have no [package]: fall back to the dir name and
    # the workspace version
    name = pkg.get("name") or repo.rstrip("/").rsplit("/", 1)[-1]
    local = pkg.get("version") or ws.get("version", "")
    data = {
        "status": "ok",
        "crate": name,
        "version_local": local,
        "workspace_crates": workspace_crates(repo),
        "source": f"https://crates.io/crates/{name}",
    }
    try:
        payload = crates if crates is not None else fetch_crates(name)
        crate = payload.get("crate", {})
        data["version_published"] = crate.get("max_version")
        data["downloads"] = crate.get("downloads", 0)
        data["downloads_recent"] = crate.get("recent_downloads", 0)
    except Exception as exc:  # loud degradation, never a silent zero
        data["status"] = "error"
        data["error"] = f"crates.io: {exc}"[:200]
    return em.envelope(
        "cargo",
        data,
        at,
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--crates-file")
    ap.add_argument("--now")
    ap.add_argument("-o", "--out", default="-")
    args = ap.parse_args()
    crates = None
    if args.crates_file:
        with open(args.crates_file) as fh:
            crates = json.load(fh)
    env = collect(args.repo, crates, args.now)
    text = em.dumps(env)
    if args.out == "-":
        print(text, end="")
    else:
        em.write(args.out, env)


if __name__ == "__main__":
    main()

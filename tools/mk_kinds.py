#!/usr/bin/env python3
"""estate.data kind registry generator (SimpleInfrastructureStack? no:
estate-registries#2, batch-3 item 191).

Harvests every estate.data envelope kind across the estate: bounded scan of
repo JSON files (<= 2 MB, *.json, target/vendor/git excluded) plus the
workstation state directories. One address answering "which kinds exist,
where" (EP-6/EP-7); consumers: SECURITY-STANDARD SV-5, VERSION-MAP, the
envelope standard.

Output: kinds/registry.json (estate.data v1) + kinds/registry.md (index).
Regenerates on every build on hosts with the dev tree; other hosts keep the
last committed copy.
"""
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEV = os.path.expanduser("~/dev/src/github.com/WyattAu")
STATE_ROOTS = [
    os.path.expanduser("~/.local/share/clawdius"),
    os.path.expanduser("~/.local/share/estate"),
]

KIND_RE = '"kind":'


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def scan_file(path):
    """Return kind string if path is an estate.data envelope, else None."""
    try:
        if os.path.getsize(path) > 2 * 1024 * 1024:
            return None
        with open(path, "rb") as f:
            head = f.read(64)
        if b'"fmt"' not in head or b"estate.data" not in head:
            return None
        with open(path, errors="replace") as f:
            data = json.load(f)
        kind = data.get("kind") if isinstance(data, dict) else None
        ver = data.get("ver") if isinstance(data, dict) else None
        if kind and isinstance(kind, str):
            return kind, ver
    except (json.JSONDecodeError, OSError, UnicodeDecodeError):
        pass
    return None


def main():
    if not os.path.isdir(DEV):
        print("kinds: dev tree absent; keeping last committed registry")
        return 0
    found = defaultdict(lambda: {"files": 0, "repos": set(), "vers": set()})
    for dirpath, dirnames, filenames in os.walk(DEV):
        dirnames[:] = [d for d in dirnames
                       if d not in (".git", "target", "node_modules",
                                    "vendor", "dist", ".lake", ".venv")]
        for fn in filenames:
            if not fn.endswith(".json"):
                continue
            r = scan_file(os.path.join(dirpath, fn))
            if r:
                kind, ver = r
                repo = dirpath.split(os.sep)
                found[kind]["files"] += 1
                found[kind]["repos"].add("/".join(repo[repo.index("WyattAu") + 1:][:1]) if "WyattAu" in repo else dirpath)
                if ver is not None:
                    found[kind]["vers"].add(ver)
    for root in STATE_ROOTS:
        if not os.path.isdir(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            for fn in filenames:
                r = scan_file(os.path.join(dirpath, fn))
                if r:
                    kind, ver = r
                    found[kind]["files"] += 1
                    found[kind]["repos"].add(dirpath.replace(os.path.expanduser("~"), "~"))
                    if ver is not None:
                        found[kind]["vers"].add(ver)

    records = [{"kind": k,
                "files": v["files"],
                "repos": sorted(v["repos"])[:8],
                "repo_count": len(v["repos"]),
                "vers": sorted(v["vers"])}
               for k, v in sorted(found.items())]
    agg = envelope("estate.registries.kinds", {
        "generated_by": "tools/mk_kinds.py",
        "count": len(records),
        "kinds": records,
    })
    out = os.path.join(REPO, "kinds", "registry.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, indent=1)
        f.write("\n")
    os.replace(tmp, out)

    lines = ["# estate.data kind registry (generated; edit tools/mk_kinds.py)",
             "", "One address for every envelope kind (EP-6).", "",
             "| Kind | Files | Repos | Versions |", "|---|---|---|---|"]
    for r in records:
        lines.append("| `%s` | %d | %d | %s |"
                     % (r["kind"], r["files"], r["repo_count"],
                        ",".join(map(str, r["vers"])) or "-"))
    lines.append("")
    with open(os.path.join(REPO, "kinds", "registry.md"), "w") as f:
        f.write("\n".join(lines))
    print("kinds: %d kinds registered" % len(records))
    return 0


if __name__ == "__main__":
    sys.exit(main())

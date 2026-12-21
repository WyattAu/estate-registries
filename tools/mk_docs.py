#!/usr/bin/env python3
"""Documentation index generator (estate.docs.index).

Scans registered docs (those with doc-format v1 front matter) and writes
docs/index.json: one entry per doc with its id, kind, status, version,
path, title, relationships, oracle and content hash. Sorted by id for a
deterministic build product.

Usage: mk_docs.py [PATHS...] [--root REPO]
Default paths: adr docs policy.
"""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lint_docs import gather, parse_front_matter, title_of  # noqa: E402


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def build_index(root, paths):
    entries = []
    for path in gather(root, paths):
        rel = os.path.relpath(path, root)
        meta, body = parse_front_matter(path)
        if meta is None or not meta.get("id"):
            continue
        with open(path, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        entries.append({
            "id": meta["id"],
            "kind": meta.get("kind", ""),
            "status": meta.get("status", ""),
            "version": int(meta.get("version", 1)),
            "path": rel,
            "title": title_of(body),
            "supersedes": meta.get("supersedes", []) if isinstance(meta.get("supersedes", []), list) else [],
            "superseded_by": meta.get("superseded-by", ""),
            "relates_to": meta.get("relates-to", []) if isinstance(meta.get("relates-to", []), list) else [],
            "oracle": meta.get("oracle", ""),
            "owner": meta.get("owner", ""),
            "sha256": digest,
        })
    entries.sort(key=lambda e: e["id"])
    return envelope("estate.docs.index", {
        "generated_by": "tools/mk_docs.py",
        "count": len(entries),
        "docs": entries,
    })


def main(argv):
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    paths = []
    it = iter(argv)
    for a in it:
        if a == "--root":
            root = os.path.expanduser(next(it))
        else:
            paths.append(a)
    if not paths:
        paths = ["adr", "docs", "policy"]
    agg = build_index(root, paths)
    out = os.path.join(root, "docs", "index.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(agg, fh, sort_keys=True, indent=1)
        fh.write("\n")
    os.replace(tmp, out)
    print("docs index: %d registered docs" % agg["data"]["count"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

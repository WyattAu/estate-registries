#!/usr/bin/env python3
"""REQ traceability: every REQ id in a doc resolves to evidence.

Anchors are `REQ-<AREA>-<NAME>` tokens. Docs declare them (the promise);
tests and gates cite them in comments or names (the enforcement). The
check fails on a declared-but-unenforced anchor and warns on an
enforced-but-undeclared one (typo detection both ways).

Usage:
  check_req_anchors.py [--root REPO] [--evidence PATH]... [DOC_PATHS...]

Default doc paths: adr docs policy. Default evidence paths: tools/tests,
scripts, .github/workflows (in-repo). Cross-repo enforcement: pass
--evidence with a directory; its REQ citations merge with the in-repo
ones (e.g. the web-estate app that enforces REQ-SITE-*).
"""
import os
import re
import sys

REQ = re.compile(r"REQ-[A-Z0-9]+(?:-[A-Z0-9]+)*")
DEFAULT_DOCS = ["adr", "docs", "policy"]
DEFAULT_EVIDENCE = ["tools/tests", "scripts", ".github/workflows"]
SKIP_DIRS = {"target", ".git", "node_modules", "dist", ".astro"}


def walk_files(root, paths, retries=2):
    """Walk with one retry per directory: the dev tree flaps (btrfs), and
    os.walk silently swallows scandir errors, which would hide files from
    the scan and produce a false FAIL."""
    files = []
    for rel in paths:
        p = os.path.join(root, rel) if not os.path.isabs(rel) else rel
        p = os.path.expanduser(p)
        if os.path.isfile(p):
            files.append(p)
        elif os.path.isdir(p):
            for dirpath, dirnames, names in os.walk(p):
                dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
                for n in sorted(names):
                    if n.endswith((".md", ".py", ".mjs", ".js", ".ts", ".sh", ".yml", ".yaml", ".toml")):
                        files.append(os.path.join(dirpath, n))
        else:
            # transient invisibility: retry the listing once
            import time
            time.sleep(0.5)
            if os.path.isfile(p):
                files.append(p)
            elif os.path.isdir(p):
                for dirpath, dirnames, names in os.walk(p):
                    dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
                    for n in sorted(names):
                        if n.endswith((".md", ".py", ".mjs", ".js", ".ts", ".sh", ".yml", ".yaml", ".toml")):
                            files.append(os.path.join(dirpath, n))
    return sorted(set(files))


def scan_req_ids(files, root):
    found = {}
    for path in files:
        label = os.path.relpath(path, root) if not os.path.isabs(path) else path
        try:
            with open(path, errors="replace") as fh:
                for rid in set(REQ.findall(fh.read())):
                    found.setdefault(rid, []).append(label)
        except OSError:
            continue
    return found


def main(argv):
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    strict = "--strict" in argv
    doc_paths, evidence_paths = [], []
    it = iter(argv)
    while True:
        try:
            a = next(it)
        except StopIteration:
            break
        if a == "--root":
            root = os.path.expanduser(next(it))
        elif a == "--evidence":
            evidence_paths.append(next(it))
        elif a == "--strict":
            continue
        else:
            doc_paths.append(a)
    if not doc_paths:
        doc_paths = DEFAULT_DOCS
    if not evidence_paths:
        evidence_paths = list(DEFAULT_EVIDENCE)

    docs = scan_req_ids(walk_files(root, doc_paths), root)
    evidence = scan_req_ids(walk_files(root, evidence_paths), root)

    errors = [
        f"{rid}: declared in {', '.join(where)} but no test or gate cites it"
        for rid, where in sorted(docs.items())
        if rid not in evidence
    ]
    warnings = [
        f"{rid}: cited in {', '.join(where)} but no doc declares it"
        for rid, where in sorted(evidence.items())
        if rid not in docs
    ]
    for w in warnings:
        print(f"warn: {w}")
    for e in errors:
        print(f"FAIL: {e}")
    if errors:
        return 1
    print(f"req anchors: ok ({len(docs)} declared, {len(evidence)} enforced)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

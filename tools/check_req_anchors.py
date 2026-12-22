#!/usr/bin/env python3
"""REQ traceability: every REQ id in a doc resolves to evidence.

Anchors are `REQ-<AREA>-<NAME>` tokens. Docs declare them (this is the
promise); tests and gates cite them in comments or names (this is the
enforcement). The check fails on a declared-but-unenforced anchor and
warns on an enforced-but-undeclared one (typo detection both ways).

Usage:
  check_req_anchors.py [--root REPO] [DOC_PATHS...]

Default doc paths: adr docs policy. Evidence paths: tools/tests,
scripts, .github/workflows.
"""
import os
import re
import sys

REQ = re.compile(r"REQ-[A-Z0-9]+(?:-[A-Z0-9]+)*")
DEFAULT_DOCS = ["adr", "docs", "policy"]
EVIDENCE = ["tools/tests", "scripts", ".github/workflows"]


def gather(root, paths):
    files = []
    for rel in paths:
        p = os.path.join(root, rel)
        if os.path.isfile(p):
            files.append(p)
        elif os.path.isdir(p):
            for dirpath, dirnames, names in os.walk(p):
                dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
                for n in sorted(names):
                    if n.endswith((".md", ".py", ".mjs", ".js", ".ts", ".sh", ".yml", ".yaml")):
                        files.append(os.path.join(dirpath, n))
    return sorted(set(files))


def scan(root, doc_paths, evidence_paths):
    declared, enforced = {}, {}
    for path in gather(root, doc_paths):
        with open(path, errors="replace") as fh:
            for rid in set(REQ.findall(fh.read())):
                declared.setdefault(rid, []).append(os.path.relpath(path, root))
    for path in gather(root, evidence_paths):
        with open(path, errors="replace") as fh:
            for rid in set(REQ.findall(fh.read())):
                enforced.setdefault(rid, []).append(os.path.relpath(path, root))
    return declared, enforced


def check(root, doc_paths, evidence_paths):
    declared, enforced = scan(root, doc_paths, evidence_paths)
    errors = [
        f"{rid}: declared in {', '.join(where)} but no test or gate cites it"
        for rid, where in sorted(declared.items())
        if rid not in enforced
    ]
    warnings = [
        f"{rid}: cited in {', '.join(where)} but no doc declares it"
        for rid, where in sorted(enforced.items())
        if rid not in declared
    ]
    return errors, warnings


def main(argv):
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    paths = []
    it = iter(argv)
    for a in it:
        if a == "--root":
            root = os.path.expanduser(next(it))
        else:
            paths.append(a)
    errors, warnings = check(root, paths or DEFAULT_DOCS, EVIDENCE)
    for w in warnings:
        print(f"warn: {w}")
    for e in errors:
        print(f"FAIL: {e}")
    if errors:
        return 1
    print("req anchors: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

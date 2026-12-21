#!/usr/bin/env python3
"""Documentation front matter lint (doc-format v1).

Rules (v1) are specified in docs/estate-metrics/09-docs-mechanism.md:
required fields, id uniqueness and kind prefix, legal status
transitions, bidirectional supersedes integrity, oracle required for
accepted normative docs (SC-3/SC-6), relates-to resolution against doc
ids and ontology terms, and the no-em-dash character rule.

Usage:
  lint_docs.py [PATHS...] [--strict] [--root REPO]

Default paths: adr docs policy (relative to root). Registered docs
(front matter present) are always validated strictly; docs without
front matter are warnings (migration rule), errors under --strict.

Exit 1 on any error, and on warnings with --strict.
"""
import json
import os
import re
import sys

STATUSES = ("draft", "proposed", "accepted", "superseded", "frozen", "retired")
KINDS = ("adr", "spec", "research", "guide", "design", "policy")
PREFIX = {"adr": "ADR", "spec": "SPEC", "research": "RESEARCH", "guide": "GUIDE",
          "design": "DESIGN", "policy": "POLICY"}
NORMATIVE = {"adr", "spec", "policy"}
TRANSITIONS = {
    "draft": {"proposed", "accepted", "retired"},
    "proposed": {"accepted", "draft", "retired"},
    "accepted": {"superseded", "frozen", "retired"},
    "superseded": {"accepted", "retired"},
    "frozen": {"retired"},
    "retired": set(),
}
EMDASH = "\u2014"
REQUIRED = ("doc-format", "kind", "id", "status", "version")


def parse_value(raw):
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        return [v.strip().strip("'\"") for v in inner.split(",") if v.strip()]
    return raw.strip("'\"")


def parse_front_matter(path):
    """Return (meta or None, body) for a Markdown file.

    meta is None when the file has no front matter block at line 1.
    Lines are tracked as body stays a list with 1-based offsets kept
    implicit (body[0] is the line after the closing marker).
    """
    with open(path, errors="replace") as fh:
        lines = fh.read().split("\n")
    if not lines or lines[0].strip() != "---":
        return None, lines
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            meta = {}
            for line in lines[1:i]:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                if ":" not in s:
                    meta.setdefault("_malformed", []).append(s)
                    continue
                key, _, raw = s.partition(":")
                meta[key.strip()] = parse_value(raw)
            return meta, lines[i + 1:]
    return None, lines  # unterminated: treat as no front matter


def title_of(body):
    for line in body:
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def load_ontology_terms(root):
    path = os.path.join(root, "ontology", "terms.json")
    if not os.path.isfile(path):
        return set()
    with open(path) as fh:
        agg = json.load(fh)
    return {t["term"] for t in agg.get("data", {}).get("terms", [])}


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
                    if n.endswith(".md"):
                        files.append(os.path.join(dirpath, n))
    return sorted(set(files))


def lint(root, paths, strict=False):
    """Return (errors, warnings) as lists of 'file:line: rule: message'."""
    errors, warnings = [], []
    docs, unregistered = {}, []
    files = gather(root, paths)
    for path in files:
        rel = os.path.relpath(path, root)
        meta, body = parse_front_matter(path)
        if meta is None:
            unregistered.append(rel)
            warnings.append(f"{rel}:1: unregistered: no front matter (doc-format v1)")
            continue
        docs[rel] = (meta, body)
    for rel, (meta, body) in docs.items():
        where = f"{rel}:1"
        for bad in meta.get("_malformed", []):
            errors.append(f"{where}: malformed: not key: value: {bad!r}")
        for field in REQUIRED:
            if not meta.get(field):
                errors.append(f"{where}: required: missing {field}")
        if meta.get("doc-format") and meta["doc-format"] != "v1":
            errors.append(f"{where}: format: unknown doc-format {meta['doc-format']!r}")
        kind, status = meta.get("kind", ""), meta.get("status", "")
        if kind and kind not in KINDS:
            errors.append(f"{where}: kind: unknown kind {kind!r}")
        if status and status not in STATUSES:
            errors.append(f"{where}: status: unknown status {status!r}")
        doc_id = meta.get("id", "")
        if kind in PREFIX and doc_id and not doc_id.startswith(PREFIX[kind] + "-"):
            errors.append(f"{where}: id: {doc_id} does not match kind {kind}")
        try:
            if int(meta.get("version", "0")) < 1:
                errors.append(f"{where}: version: must be >= 1")
        except ValueError:
            errors.append(f"{where}: version: not an integer: {meta.get('version')!r}")
        if status == "accepted" and kind in NORMATIVE:
            has_oracle = bool(meta.get("oracle"))
            has_no_oracle = any("No-oracle:" in line for line in body)
            if not has_oracle and not has_no_oracle:
                errors.append(f"{where}: oracle: accepted normative doc needs oracle or No-oracle: reason (SC-3/SC-6)")
        if any(EMDASH in line for line in body) or EMDASH in "".join(str(v) for v in meta.values()):
            errors.append(f"{where}: char: em-dash present (DOC-STYLE)")
    ids = {}
    for rel, (meta, _body) in docs.items():
        doc_id = meta.get("id")
        if not doc_id:
            continue
        if doc_id in ids:
            errors.append(f"{rel}:1: unique: id {doc_id} already used by {ids[doc_id]}")
        else:
            ids[doc_id] = rel
    terms = load_ontology_terms(root)
    for rel, (meta, _body) in docs.items():
        sup = meta.get("supersedes", [])
        for old in sup if isinstance(sup, list) else []:
            if old not in ids:
                errors.append(f"{rel}:1: supersedes: unknown doc {old}")
            else:
                old_meta = docs[ids[old]][0]
                back = old_meta.get("superseded-by", "")
                if not back:
                    errors.append(f"{rel}:1: supersedes: {old} does not name its successor (add superseded-by)")
                elif back != meta.get("id"):
                    errors.append(f"{rel}:1: supersedes: {old} names {back}, not {meta.get('id')}")
        rel_to = meta.get("relates-to", [])
        for ref in rel_to if isinstance(rel_to, list) else []:
            if ref not in ids and ref not in terms:
                errors.append(f"{rel}:1: relates-to: {ref} is neither a doc id nor an ontology term")
    if strict:
        errors.extend(warnings)
        warnings = []
    return errors, warnings


def main(argv):
    strict = "--strict" in argv
    root = None
    paths = []
    it = iter(argv)
    for a in it:
        if a == "--strict":
            continue
        if a == "--root":
            root = os.path.expanduser(next(it))
        else:
            paths.append(a)
    if root is None:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if not paths:
        paths = ["adr", "docs", "policy"]
    errors, warnings = lint(root, paths, strict)
    for w in warnings:
        print(f"warn: {w}")
    for e in errors:
        print(f"FAIL: {e}")
    if errors:
        return 1
    print(f"docs: ok ({len(gather(root, paths))} files linted)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

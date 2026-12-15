#!/usr/bin/env python3
"""Definition-of-done registry (Phase C rung 1).

One acceptance table keyed by artifact kind — collapses the three
parallel acceptance regimes (CI tiers, SPEC-CORE REQ anchors,
skill-forge budgets) into one address (EP-2). Gates cite their canon
source (OMNI-CORE invariant numbers where applicable).

Output: dod/registry.json (estate.data v1).
"""
import json
import os
import sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DOD = [
    {"kind": "crate", "gates": [
        "scripts canonical; CI runs exactly those scripts (OMNI-CORE 1)",
        "thin Makefile with the standard verbs (OMNI-CORE 2)",
        "nix flake devShell as system-dep source of truth (OMNI-CORE 4)",
        "pre-commit mirrors CI gates (OMNI-CORE 6)",
        "CI shape: push+PR, monthly bitrot cron, experimental leg (OMNI-CORE 7)",
        "gitleaks/typos hooks; least-privilege workflow permissions (OMNI-CORE 10)",
        "semver gate green; 0.x minors break, 1.0 earned (eng-standards ADR-0041)",
        "durable state files carry the estate.data envelope (OMNI-CORE)",
    ]},
    {"kind": "canon", "gates": [
        "one concern, one document, one address (STANDARDS-MODEL SM-1)",
        "header block with Status/Version/Owner/Tiers/Oracle (SM-2)",
        "evidence class declared (STANDARDS-MODEL)",
        "projections pin-checked against canon head (SC-11)",
        "llms.txt projection gated against placeholders (OMNI-CORE 11i)",
    ]},
    {"kind": "skill", "gates": [
        "trigger-rich description (fires on the right prompts)",
        "progressive disclosure; body points at references, never restates",
        "size budget respected (skill-forge)",
        "deduped against the existing catalog (skill-forge)",
        "fleet copy hash-verified against canon (estate-registries build check)",
    ]},
    {"kind": "spec", "gates": [
        "numbered normative sections with REQ traceability anchors (SPEC-CORE)",
        "executable-oracle line per behavior (SPEC-CORE / OMNI-CORE 11f)",
        "status stamp + version (SM-2)",
        "truth tables for enumerable behavior (SPEC-CORE)",
    ]},
    {"kind": "config-template", "gates": [
        "execute-template renders and parses (opencode.jsonc verifier; nix check)",
        "TOML tables last; untouched scalar verified after edits (inc-toml-tables-swallow-scalars)",
        "scripts/ carry no template syntax (inc-scripts-are-not-templates)",
        "single global config; no sibling .json (inc-opencode-json-merge-precedence)",
    ]},
    {"kind": "script", "gates": [
        "bash -n clean",
        "guards absent deployment (not-yet-synced hosts must not page)",
        "no template syntax outside templates/",
    ]},
    {"kind": "doc", "gates": [
        "verdict first; tables for facts, prose for causes (PRESENT)",
        "voice-lint passes",
        "no narrative lessons — cite incident ids instead (EP-5)",
    ]},
    {"kind": "fleet-host", "gates": [
        "sys-check exits 0 (hourly gate)",
        "timers active where units are deployed (sys-check policy)",
    ]},
]


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def main():
    agg = envelope("estate.registries.dod", {
        "generated_by": "tools/mk_dod.py",
        "kinds": sorted(DOD, key=lambda d: d["kind"]),
    })
    path = os.path.join(REPO, "dod", "registry.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, path)
    print("dod: %d artifact kinds registered" % len(DOD))
    return 0


if __name__ == "__main__":
    sys.exit(main())

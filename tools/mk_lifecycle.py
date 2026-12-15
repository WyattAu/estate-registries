#!/usr/bin/env python3
"""Lifecycle registry (Phase C rung 2).

One address for every estate cadence/TTL (EP-2): timers, gates, and
staleness thresholds with their mechanism, rationale, and evidence.
Scattered literals ("1h idle", "hourly", "Mon 06:30", "30d") resolve
here; the lint's staleness thresholds cite this registry.

Output: lifecycle/registry.json (estate.data v1).
"""
import json
import os
import sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CZ = os.path.expanduser("~/.local/share/chezmoi")
SD = os.path.expanduser("~/.local/share/standards-dist")
REG = os.path.expanduser("~/dev/src/github.com/WyattAu/estate-registries")

LIFECYCLE = [
    {"id": "disk-janitor", "what": "reclaim idle build artifacts",
     "cadence": "hourly at :30", "mechanism": "systemd user timer",
     "rationale": "volatile compute state must not accumulate on the boot drive",
     "evidence": [CZ + "/private_dot_config/systemd/user/disk-janitor.timer"]},
    {"id": "disk-alert", "what": "disk usage alerting",
     "cadence": "every 15 min", "mechanism": "systemd user timer",
     "rationale": "pressured disks page before janitor thresholds bite",
     "evidence": [CZ + "/private_dot_config/systemd/user/disk-alert.timer"]},
    {"id": "sys-check", "what": "fleet smoke gate + Telegram paging",
     "cadence": "hourly", "mechanism": "scheduled run of scripts/sys-check",
     "rationale": "declared state drifts; drift must page within an hour",
     "evidence": [CZ + "/scripts/sys-check"]},
    {"id": "estate-concept-lint", "what": "redundancy candidates queue",
     "cadence": "weekly Mon 06:30 (+600s jitter, persistent)",
     "mechanism": "systemd user timer",
     "rationale": "EP-8: the lint proposes; queued triage beats episodic audits",
     "evidence": [CZ + "/private_dot_config/systemd/user/estate-concept-lint.timer"]},
    {"id": "fleet-capability-sweep", "what": "external capability discovery, deduped against installed",
     "cadence": "weekly Mon 07:30", "mechanism": "systemd user timer",
     "rationale": "capability discovery is scheduled, not reactive",
     "evidence": [CZ + "/private_dot_config/systemd/user/fleet-capability-sweep.timer"]},
    {"id": "ci-image-refresh", "what": "Forgejo CI image pre-pull",
     "cadence": "daily 04:00", "mechanism": "systemd user timer",
     "rationale": "runners never pull cold at job time",
     "evidence": [CZ + "/private_dot_config/systemd/user/ci-image-refresh.timer"]},
    {"id": "arch-update-hold", "what": "hold arch-update.timer during sys-sync",
     "cadence": "per sys-sync run (trap-restored)",
     "mechanism": "script trap in sys-sync",
     "rationale": "a mid-play pacman transaction tears ansible's lazy imports",
     "evidence": [CZ + "/scripts/sys-sync:27"]},
    {"id": "pre-sys-sync-snapshot", "what": "snapper pre snapshot",
     "cadence": "per sys-sync run", "mechanism": "script step in sys-sync",
     "rationale": "rollback point before declared state changes",
     "evidence": [CZ + "/scripts/sys-sync:33"]},
    {"id": "sys-save-nix-gate", "what": "nix opencode-config check before fleet push",
     "cadence": "per config-relevant save", "mechanism": "gate in sys-save",
     "rationale": "config changes are validated hermetically before leaving the host",
     "evidence": [os.path.expanduser("~/AGENTS.md") + ":59"]},
    {"id": "graph-staleness", "what": "meta-graph age threshold",
     "cadence": "30 days", "mechanism": "lint threshold (lint.py)",
     "rationale": "EP-7: a stale map is a wrong map; flag for regeneration",
     "evidence": [REG + "/lint/lint.py:29"]},
    {"id": "standards-dist-pin", "what": "projection pin freshness (SC-11)",
     "cadence": "every build.sh --check", "mechanism": "build gate in standards-dist",
     "rationale": "projections must never silently trail their canons",
     "evidence": [SD + "/build.sh"]},
]


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def main():
    agg = envelope("estate.registries.lifecycle", {
        "generated_by": "tools/mk_lifecycle.py",
        "entries": sorted(LIFECYCLE, key=lambda e: e["id"]),
    })
    path = os.path.join(REPO, "lifecycle", "registry.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, path)
    print("lifecycle: %d cadences registered" % len(LIFECYCLE))
    return 0


if __name__ == "__main__":
    sys.exit(main())

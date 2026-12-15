#!/usr/bin/env python3
"""Unified cost model v0 (ADR-0001 queued item).

Joins the estate cost ledgers into one schema with DECLARED coverage —
ingestion is honest about what it reads and what it does not yet:

  ingested:  harness-cost per-session JSON (ECC cost-tracker Stop hook);
             archived to a durable location because /tmp is janitor-reaped
             after 1h idle (inc-cost-ledger-in-tmp)
  declared:  standards-dist context_report.py (token/context cost, runs on
             demand); clawdius governor state (policy, not cost payload)
  missing:   human-time (no ledger exists)

Output: cost/cost-model.json (estate.data v1).
"""
import glob
import json
import os
import shutil
import sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE = os.path.expanduser("~/.local/state/estate-registries/cost")
CONTEXT_REPORT = os.path.expanduser("~/.local/share/standards-dist/scripts/context_report.py")
CLAWDIUS_STATE = os.path.expanduser("~/.local/share/clawdius/fleet-state.json")


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def ingest_harness():
    files = sorted(glob.glob(os.path.join(os.environ.get("TMPDIR", "/tmp"),
                                          "harness-cost-*.json")))
    sessions, cost_sum = 0, 0.0
    os.makedirs(ARCHIVE, exist_ok=True)
    for f in files:
        try:
            rec = json.load(open(f))
            cost_sum += float(rec.get("cost_usd", 0) or 0)
            sessions += 1
            dst = os.path.join(ARCHIVE, os.path.basename(f))
            if not os.path.exists(dst):  # durable copy; /tmp copy is volatile
                shutil.copy2(f, dst)
        except (json.JSONDecodeError, OSError, ValueError):
            continue
    return {"files": len(files), "sessions": sessions, "cost_usd": round(cost_sum, 4),
            "archive": ARCHIVE}


def main():
    harness = ingest_harness()
    declared = []
    if os.path.isfile(CONTEXT_REPORT):
        declared.append({"source": "context_report.py", "path": CONTEXT_REPORT,
                         "note": "token/context cost; run on demand, not ingested here"})
    if os.path.isfile(CLAWDIUS_STATE):
        with open(CLAWDIUS_STATE) as f:
            state = json.load(f)
        declared.append({"source": "clawdius governor", "path": CLAWDIUS_STATE,
                         "note": "bare JSON, no estate.data envelope (inc-clawdius-bare-json-state); "
                                 "keys=%s; no cost payload found" % ",".join(sorted(state.keys()))})
    agg = envelope("estate.registries.cost", {
        "generated_by": "tools/mk_cost.py",
        "coverage": {
            "ingested": [{"source": "harness-cost", **harness}],
            "declared": declared,
            "missing": ["human-time (no ledger exists)"],
        },
        "totals": {"usd_ingested": harness["cost_usd"], "sessions_ingested": harness["sessions"]},
    })
    path = os.path.join(REPO, "cost", "cost-model.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, path)
    print("cost: ingested %d session files ($%.4f archived); %d declared sources"
          % (harness["sessions"], harness["cost_usd"], len(declared)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

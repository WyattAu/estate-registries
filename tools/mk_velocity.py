#!/usr/bin/env python3
"""Velocity report generator (Phase-4 measurement regime, built before
the data so the schema accumulates from the first recorded week).

Consumes committed registries plus, when the engineering repo is present,
the estate-audit offline findings. Metrics the report cannot source yet
are declared under coverage.missing — honest v0.

Output: velocity/report.json (estate.data v1).
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.expanduser("~/dev/src/github.com/WyattAu/engineering-standards")
L0 = os.path.expanduser("~/.config/opencode/instructions/estate-registries.md")


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def load(path):
    try:
        with open(os.path.join(REPO, path)) as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return None


def main():
    incidents = load("incidents/aggregate.json")
    claims = load("claims/registry.json")
    graph = load("graph/estate.meta.graph.json")
    candidates = load("lint/candidates.json")

    by_class, dated = {}, []
    if incidents:
        for r in incidents["data"]["records"]:
            by_class[r["klass"]] = by_class.get(r["klass"], 0) + 1
            if r["date"] != "unrecorded":
                dated.append(r["date"])
    weekly = {}
    for d in sorted(dated):
        week = d[:8] + "w"  # ISO year-week approximation: YYYY-MMww
        weekly[week] = weekly.get(week, 0) + 1

    managed_ratio = None
    if claims:
        idx = claims["data"].get("claims_indexed", 0)
        if idx:
            managed_ratio = round(claims["data"].get("managed_copies_collapsed", 0) / idx, 3)

    l0_bytes = os.path.getsize(L0) if os.path.isfile(L0) else None

    drift, debt = None, None
    if os.path.isdir(ENG):
        raw = subprocess.run(
            ["python3", ENG + "/scripts/estate-audit.py", "--offline", "--json"],
            capture_output=True, text=True)
        try:
            kinds = {}
            for f in json.loads(raw.stdout).get("findings", []):
                kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
            drift, debt = kinds.get("drift"), kinds.get("debt")
        except (json.JSONDecodeError, OSError):
            pass

    metrics = {
        "incidents_total": incidents["data"]["count"] if incidents else None,
        "incidents_by_class": dict(sorted(by_class.items())),
        "incidents_dated_weekly": dict(sorted(weekly.items())),
        "drift_open": drift,
        "coverage_debt_open": debt,
        "claims_managed_ratio": managed_ratio,
        "l0_pointer_bytes": l0_bytes,
        "l0_pointer_est_tokens": round(l0_bytes / 4) if l0_bytes else None,
        "graph_nodes": len(graph["data"]["repos"]) if graph else None,
        "lint_candidates_open": candidates["data"]["count"] if candidates else None,
        # Declared v0: the measurement sources for these do not exist yet.
        "gate_latency_seconds": None,
        "port_train_latency_days": None,
    }
    agg = envelope("estate.registries.velocity", {
        "generated_by": "tools/mk_velocity.py",
        "metrics": metrics,
        "coverage": {
            "ingested": ["incidents", "claims", "graph", "lint-candidates",
                         "L0 pointer", "estate-audit findings (host-present runs)"],
            "declared_not_ingested": ["context_report.py per-session cost"],
            "missing": ["triage-latency history", "drift opened/closed history "
                        "(begins with first pin-train runs)"],
        },
    })
    out = os.path.join(REPO, "velocity", "report.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, out)
    print("velocity: incidents=%s drift=%s debt=%s l0=%sB candidates=%s" % (
        metrics["incidents_total"], metrics["drift_open"],
        metrics["coverage_debt_open"], metrics["l0_pointer_bytes"],
        metrics["lint_candidates_open"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

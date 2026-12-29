#!/usr/bin/env python3
"""Task-queue generator (the coordinator-optional loop's last piece).

Producers (gates, dispatchers, sessions) append tasks here; any idle
session claims one (repo-lease on the target + status -> claimed), does
the work, re-runs the gate, and the closure is recorded. Nothing is
discussed in prose that isn't a queue entry.

Output: worklists/task-queue.json (estate.data v1).
"""
import json
import os
import sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}

# Seed tasks (v0). Each: id, title, target, status, recipe (pointer to
# the proven pattern or doc), evidence (file:line or artifact), claimant.
TASKS = [
    dict(id="task-units-kit-adoption",
         title="adopt units-kit across crates with duplicate unit literals",
         target="estate crates (56 const-dup findings: worklists/coverage-debt.json siblings + lint/candidates.json type=const-dup)",
         status="open",
         recipe="units-kit 0.2.0 published; per-crate: replace literal sites with units-kit consts, release, consumer pin bump (pin-train catches)",
         evidence="lint/candidates.json candidates type=const-dup (56 findings, site counts per entry)",
         claimant=""),
    dict(id="task-exec-core-lifo-fairness-decision",
         title="exec-core: add a fairness mechanism to the ready queue or document the LIFO non-guarantee",
         target="executor-kit (crates/exec-core/src/task.rs — Treiber-stack ready queue, M3 design)",
         status="owner-decision",
         recipe="either a fair re-queue lane or an explicit documented non-guarantee; the reproducing test is tests/conc_composition.rs section executor_drives (#[ignore]d, inc-exec-lifo-ready-queue-starvation)",
         evidence="estate-registries incidents/inc-exec-lifo-ready-queue-starvation; probe evidence: consumer 4.5M polls while producer never polled",
         claimant="executor-kit owner"),
    dict(id="task-x402-top3-security-fixes",
         title="x402-gate: fix the review's top-3 before deployment prep goes live",
         target="x402-gate (attested amount into VerifiedPayment; health probe writer; attested payer + limiter eviction + reqwest timeouts)",
         status="owner-in-progress",
         recipe="docs/SECURITY-REVIEW-2026-12-21.md Top-3 (the full findings table with file:line is in this repo's docs)",
         evidence="x402-gate docs/SECURITY-REVIEW-2026-12-21.md; estate-registries incidents inv-money-path x5",
         claimant="x402-gate session (deployment prep in flight)"),
    dict(id="task-clawdius-envelope-verify",
         title="clawdius: verify fleet-state.json is envelope-form after the first mutating fleet verb",
         target="clawdius gateway (datafmt eager migration deployed)",
         status="operator-trigger",
         recipe="operator sends one mutating fleet verb via Telegram; then grep '\"fmt\": \"estate.data\"' on the state file; if still bare, reopen inc-clawdius-bare-json-state with the evidence",
         evidence="estate-registries incidents/inc-clawdius-bare-json-state (final evidence: bare FleetState shape, correctly ignored by the Persisted fallback)",
         claimant=""),
]


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def main():
    by_status = {}
    for t in TASKS:
        by_status[t["status"]] = by_status.get(t["status"], 0) + 1
    agg = envelope("estate.registries.task-queue", {
        "generated_by": "tools/mk_taskqueue.py",
        "count": len(TASKS),
        "by_status": dict(sorted(by_status.items())),
        "protocol": ("producers append via tools/mk_taskqueue.py TASKS; consumers claim "
                     "with repo-lease on the target + status->claimed; closures re-run "
                     "the gate and flip status->done"),
        "tasks": sorted(TASKS, key=lambda t: t["id"]),
    })
    out = os.path.join(REPO, "worklists", "task-queue.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, out)
    print("task-queue: %d tasks (%s)" % (
        len(TASKS), ", ".join(f"{k}={v}" for k, v in sorted(by_status.items()))))
    return 0


if __name__ == "__main__":
    from datetime import datetime, timezone
    sys.exit(main())

#!/usr/bin/env python3
"""Ideas worklist generator (round 17 #40): the estate's idea queue as
durable state instead of chat history. Entries append here; the full
100-item archive from the two roadmap discussions is backfilled
incrementally (coverage.missing declares the gap).

Output: ideas/registry.json (estate.data v1).
"""
import json
import os
import sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

IDEAS = [
    # list-2 starters (round 17)
    dict(id="idea-velocity-consumer", title="wire velocity/report.json into the quarterly estate-review", status="landed-v0",
         note="velocity registry exists; consumer doc is the next step"),
    dict(id="idea-mock-protocol-conformance", title="mock-vs-trait conformance tests (stage_slot Ok(0) class)", status="landed-v0",
         note="estate-integration 1ea03e4 fixed the mock; a generic conformance check remains"),
    dict(id="idea-ignore-must-cite", title="every #[ignore] cites a resolvable registry id", status="candidate"),
    dict(id="idea-port-train-latency", title="measure pin-drift-to-merged-green per train", status="landed-v0",
         note="velocity field declared; history begins with the next train"),
    dict(id="idea-publish-order-generator", title="workspace DAG emits publish order", status="landed",
         note="engineering-standards scripts/publish-order.py, verified on pipe-kit"),
    dict(id="idea-forgejo-strangler", title="Forgejo-primary migration via strangler pattern", status="candidate"),
    dict(id="idea-ideas-registry", title="this registry: ideas as durable state", status="landed"),
    dict(id="idea-gate-latency-budget", title="per-gate runtime budget in the lifecycle registry", status="landed-v0",
         note="velocity field declared; measurement begins with the next sys-check sample"),
    # monetization pipeline (need-radar/notes/monetization-pipeline/DESIGN.md)
    dict(id="idea-monetization-pipeline", title="umbrella: demand→diagnosis→fix pipeline with stage-gated revenue", status="candidate",
         note="design doc at need-radar/notes/monetization-pipeline/DESIGN.md"),
    dict(id="idea-demand-feed-pack", title="external demand-feed pack: reggap/trendkit/opphub/policylens digests into intel/", status="landed-v0",
         note="need-radar c0d0f48: 5 writers + `make intel`, idempotent, top-20 cap; eval top5 1.00; trendkit/opphub writers wait on their CLIs"),
    dict(id="idea-opportunity-scorer", title="rank by evidence × time-to-money × risk on top of coverage cost", status="landed-v0",
         note="need-radar c0d0f48: rank.rs factors + clamp, 7 unit tests, config defaults; corpus +3 money needs, eval_top5 1.00 >= 0.7"),
    dict(id="idea-revenue-tagging", title="product dimension in double-entry postings; weekly what-paid report feeding radar multipliers", status="candidate"),
    dict(id="idea-x402-endpoint-wrapper", title="x402 per-call paid endpoints for S1 digests/audits on Base, settling into the estate ledger", status="candidate",
         note="spec at need-radar/notes/monetization-pipeline/x402-wrapper.md; the one new surface"),
    dict(id="idea-company-problem-miner", title="company-problem miner: job postings, complaint threads, policy defects → need-radar digests", status="candidate",
         note="spec at need-radar/notes/monetization-pipeline/problem-miner.md; reuses opphub/contact-miner machinery"),
    # declared non-starters worth keeping visible
    dict(id="idea-ptrace-policy", title="decide ptrace_scope policy vs probe toolkit as sanctioned path", status="candidate"),
    dict(id="idea-telemetry-lake-home", title="services01 vs hosting01 for the telemetry lake before it bifurcates", status="candidate"),
    # modularity push (2026-12-26 session, proceed-all directive)
    dict(id="idea-units-kit-adoption-sweep", title="migrate ~400 unit-literal sites to units-kit (units::bytes / units::time)", status="landed-v0",
         note="units-kit 0.2.0 published on crates.io 2026-12-27 (limits:: usize mirrors added for limit sites); exemplar clusters migrated with gates green: ferro wasm-host, ai-memory workstream 11 sites, pdfcraft xtask 5 sites, ironclaw in flight; lint const-dup queue retains the 56-repo list for the continuing sweep"),
    dict(id="idea-physical-constants-tier", title="add a measured-constants tier to units-kit when ≥3 consumers exist", status="candidate",
         note="EP-3 gate: 2026-12-26 rg survey of *.rs found zero duplication of c/h/k_B/N_A/g literals — no tier until real consumers; extraction is earned, not speculative"),
    dict(id="idea-workflow-schemas", title="workflow phases as validated estate.data (orch/clawdius/crawlkit phase contracts)", status="candidate",
         note="phases currently prose+convention; envelope kinds per phase would let loops fail closed on schema drift; Goodhart caveat: per-phase optimization invites verifier-gaming, keep gates paired"),
    dict(id="idea-schema-registry", title="language-neutral schema registry: a JSON Schema per estate.data kind", status="candidate",
         note="envelope carries fmt/ver/kind but no schema; wasm/lean/python consumers validate against published schemas instead of re-reading Rust; kind owners publish, lint checks presence"),
    dict(id="idea-skill-trigger-evals", title="per-skill trigger evals + cost budgets in standards-dist projections", status="candidate",
         note="skills are canon-projected with SC-11 staleness gates; trigger fixtures (prompt → expected skill) would eval projections the way route.py --eval gates the pattern router"),
    dict(id="idea-pattern-node-gaps", title="11 incident classes no decision-graph node covers — operator triage for new nodes", status="landed-v0",
         note="landed 2026-12-27 as pattern-standards 47f926c: N32 durable state placement, N33 regenerable resource bounding, N34 wire/format compatibility, N35 evidence freshness & paired remediation; check-canon 35 nodes green, route-eval 80/80"),
]


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def main():
    by_status = {}
    for idea in IDEAS:
        by_status[idea["status"]] = by_status.get(idea["status"], 0) + 1
    agg = envelope("estate.registries.ideas", {
        "generated_by": "tools/mk_ideas.py",
        "count": len(IDEAS),
        "by_status": dict(sorted(by_status.items())),
        "ideas": sorted(IDEAS, key=lambda i: i["id"]),
        "coverage": {"missing": "full 100-item archive from the two roadmap "
                                "discussions (backfill from session logs, incrementally)"},
    })
    out = os.path.join(REPO, "ideas", "registry.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, out)
    print("ideas: %d entries (%s); archive backfill declared"
          % (len(IDEAS), ", ".join(f"{k}={v}" for k, v in sorted(by_status.items()))))
    return 0


if __name__ == "__main__":
    sys.exit(main())

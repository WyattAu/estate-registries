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
         note="2026-12-28 FINAL: 24 repos adopted (~180 sites, zero regressions, every gate anomaly evidence-resolved incl. stash-controls and 2 contract amendments). Remaining adoptable: 3 repos/24 sites, each with recorded exclusion evidence (aileron-gate1 feature-branch checkout, tape-kit hot+publish-cycle, alloc-suite live lease) — TRIPWIRE DOCTRINE: the lint auto-flags new literals forever; adoption continues opportunistically when repos are touched for their own reasons. clawdius family 401 sites behind the vendoring ESCALATION (worklists/clawdius-units-kit-vendoring.md). Excluded forever-class: forks/upstream (pgrust*, wry, tauri), foreign-branch checkouts, foreign WIP (rankhub Lean artifacts, edureel live S3 work, ldir/aileron-maint dirty trees)."),
    dict(id="idea-stats-kit-adoption-sweep", title="refactor analytics-kit/bench-kit/crawlkit percentiles onto stats-kit", status="landed-v0",
         note="stats-kit 0.1.0 (2026-12-27, on crates.io): Welford Mean/Covariance with standard errors + type-7 quantiles, six laws on exact fixtures, dual-mode std/libm. BOUNDARY (inc-census-name-grep-missed-percentile-kit): percentile-kit owns nearest-rank latency-budget percentiles (published, consumed by crawlkit-budget-check + crawlkit-scanner) — different definition, different purpose; do not unify. Census '4-repo duplication' corrected: budget-check+scanner are percentile-kit consumers, bench-kit is a fixture generator (no percentile impl) — the single type-7 duplication site was analytics-kit study.rs, ADOPTED (delegates to stats-kit, applied on research branch study/ws-g-01 where the study module lives). Iter-3: exhaustive spec-equivalence sweep in money/tests (100,010-row small domain + prime-stride ±1e6, 0 divergence, PR #11 merged)"),
    dict(id="idea-money-full-algorithm-equivalence", title="money: full specRound == rust_decimal algorithm proof via Aeneas/hax extraction (Iteration 7 'Next')", status="candidate",
         note="2026-12-28: fixture bridge (450 rows kernel-proven, PR #10) + exhaustive sweep (100,010 rows, PR #11) prove agreement on tested inputs. M1 DECIDED (research 2026-12-30): Aeneas — its Lean backend is the most mature (nightly-2026.12.29, Lean v4.38; the SymCrypt Sept-2026 paper proves 16.7 KLOC Rust via 237 KLOC Lean with agentic proofs — our exact pattern), while hax has NO Lean backend (under development) and eprint 2026/670 (Verification Facade) demonstrates translation-infidelity/spec-gaming gaps in its F* pipeline (108 axiomatized int ops). CAVEAT adopted from that paper: extraction success is not semantic fidelity — our 104k-row sweep stays as the conformance oracle. M2: charon cargo --preset=aeneas on rust_decimal, extract round_dp to Lean (i128 mantissa model, safe subset — no unsafe/loops-to-outer). M3: prove specRound == extracted. The bridge tests become M3's executable conformance oracle."),
    dict(id="idea-si-kit-adoption-sweep", title="adopt si-kit typed quantities at the mixed byte+time sites (ironclaw 20 files first)", status="candidate",
         note="si-kit 0.1.0 (2026-12-27): Bytes/Seconds/Milliseconds/Pages newtypes, mixing = compile error (P12 minimal); census: 5 repos with mixed sites (29 files); start with ironclaw wasm wrapper (limits+timeouts in one function), ferro wasm-host config; each adoption deletes a transposition-bug class"),
    dict(id="idea-physical-constants-tier", title="add a measured-constants tier to units-kit when ≥3 consumers exist", status="candidate",
         note="EP-3 gate: 2026-12-26 rg survey of *.rs found zero duplication of c/h/k_B/N_A/g literals — no tier until real consumers; post-2019 nuance: c/h/k_B/e/N_A are exact by definition (tier-1 candidates when consumers appear), G and derived are EP-1 observations (registry with date+uncertainty, never bare consts); extraction is earned, not speculative"),
    dict(id="idea-workflow-schemas", title="workflow phases as validated estate.data (orch/clawdius/crawlkit phase contracts)", status="landed-v0",
         note="v0 landed 2026-12-27: crawlkit 22addf7d emits run-trace.json per run (5 stages, kind crawlkit.run-trace.v1, schema docs/schema/run-trace.schema.json); next: trace detectors (spinning/vacuous-gate) + clawdius integration when its lanes quiet down"),
    dict(id="idea-schema-registry", title="language-neutral schema registry: a JSON Schema per estate.data kind", status="landed-v0",
         note="v0 landed 2026-12-27: estate-registries schemas/ (envelope + estate.registries.ideas) validated by python jsonschema; schema-gap lint queued 11 kinds; crawlkit added docs/schema/run-trace.schema.json same day"),
    dict(id="idea-skill-trigger-evals", title="per-skill trigger evals + cost budgets in standards-dist projections", status="candidate",
         note="skills are canon-projected with SC-11 staleness gates; trigger fixtures (prompt → expected skill) would eval projections the way route.py --eval gates the pattern router"),
    dict(id="idea-pattern-node-gaps", title="11 incident classes no decision-graph node covers — operator triage for new nodes", status="landed-v0",
         note="landed 2026-12-27 as pattern-standards 47f926c: N32 durable state placement, N33 regenerable resource bounding, N34 wire/format compatibility, N35 evidence freshness & paired remediation; check-canon 35 nodes green, route-eval 80/80"),
    # list-3 starters (round 17) — landed or evidenced 2026-12-26/29
    dict(id="idea-gate-latency-budget", title="per-gate runtime budget in the lifecycle registry", status="landed-v0",
         note="velocity field declared; measurement begins with the next sys-check sample"),
    dict(id="idea-ptrace-policy", title="decide ptrace_scope policy vs probe toolkit as sanctioned path", status="landed-v0",
         note="estate-probe script landed (chezmoi scripts); the ptrace_scope=1 constraint stands"),
    dict(id="idea-telemetry-lake-home", title="services01 vs hosting01 for the telemetry lake before it bifurcates", status="candidate"),
    dict(id="idea-repo-factory", title="Omni-template scaffolding one command: born-registered repos", status="candidate"),
    dict(id="idea-register-on-sight-generator", title="reconcile divergences -> registration PRs (7+ hand-registrations this week = evidence)", status="evidence-tripped"),
    dict(id="idea-units-kit-extraction", title="units-kit extraction: closes 56 const-dup findings in one sprint", status="evidence-tripped",
         note="fleet published units-kit 0.2.0; the findings are the adoption worklist"),
    dict(id="idea-schema-registry", title="schema registry per kind: closes the 12 schema-gap findings", status="landed-v0",
         note="tools/mk_schemas.py: 15 kinds published; data-level schemas v1 remain"),
    dict(id="idea-money-chain-release", title="money-family release train: 7 crates, double-entry =0.1.2 estate-wide", status="landed",
         note="pipe/ap/report/vat/group/ledger/accounting chain — executed by the cascade walker + fleet"),
    dict(id="idea-units-kit-adoption-ai-memory", title="units-kit adoption #2: ai-memory (187 prod sites)", status="landed",
         note="v3.2.5-wyatt.1 released; clippy fixed 5 pre-existing blockers; 3252 tests green"),
    dict(id="idea-fork-tag-suffix-convention", title="forks sharing upstream tag namespaces take -wyatt.N suffixes", status="landed",
         note="ai-memory v3.2.5-wyatt.1 precedent: upstream akitaonrails owns plain v3.x; release.yml tag==manifest check passes with the suffix and zero workflow edits"),
    dict(id="idea-probe-toolkit", title="estate-probe: instrumented test runs (detached, capped, logged)", status="landed",
         note="chezmoi scripts/estate-probe; replaces the hand-run cycle used 3x this week"),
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

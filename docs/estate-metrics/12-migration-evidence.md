---
doc-format: v1
kind: design
id: DESIGN-METRICS-12
status: accepted
version: 1
relates-to: [DESIGN-METRICS-08, ADR-0003]
owner: Wyatt Au
---

# Migration evidence: Python pilot to Rust port

**Status**: Accepted. Recorded 2026-12-22 under the strangler-migration
discipline (shadow, compare, switch, delete). Mismatch budget: zero.

## Contract compared

| Surface | Old (Python pilot) | New (Rust) |
|---|---|---|
| Render | `tools/metrics/gen_readme.py` | `estate-metrics render readme` |
| Collect | `tools/metrics/collect_all.py` | `estate-metrics collect all` |
| Output | managed README block; snapshot envelope | same |

## Comparison (same inputs, recorded output)

Harness: render both implementations against the three pilot snapshots,
and collect both against the shared fixture corpus (crates.io, gh runs
and cargo audit recordings), then diff.

| Check | Result |
|---|---|
| render fetch-kit | EQUAL |
| render civil-date | EQUAL |
| render tape-kit | EQUAL (after a fix: a zero advisory count rendered "0 open (details after fix)" instead of "0") |
| collect, shared metrics | 6 shared, 0 differ |
| Rust-only metrics | none on the fixture corpus (the extra families degrade to facts on it) |

**Verdict: zero mismatches within the recorded budget.** The one render
mismatch found was a real bug in the new path, fixed before the switch
(which is the point of the compare phase).

## Switch and delete

| Phase | Evidence |
|---|---|
| Read switch | fetch-kit CI runs the released binary with `--check` (green) |
| Write switch | all three pilot READMEs pass the Rust `--check` |
| Delete | `tools/metrics/` removed from estate-registries; the pointer lives in the README of this directory set |

## Rollback

Before the delete, the old path was one `git revert` away (the pilot is a
single directory in the canon repo). After the delete, the evidence
above is the record that nothing needs to come back.

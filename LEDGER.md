# Plan ledger — estate registries rollout

Append-only. Status: table is truth; re-read first after compaction.

| Task | Status | Evidence | Next |
|---|---|---|---|
| P0 policy canon (EP-1..8) | done | `policy/EXTRACTION-POLICY.md` | ADR on first revision |
| P1 incident registry + backfill | done | `incidents/records/` (16 records), `incidents/aggregate.json` | new incidents via `tools/mk_incidents.py` |
| P2 ontology (index-first) | done | `ontology/terms.json`, `ontology/terms.md` | resolve `L0` ambiguity (lint candidate) |
| P3 estate meta-graph | done | `graph/estate.meta.graph.json`, `tools/mk_graph.py` | switch consumers off re-derivation |
| P4 concept-lint + timer | done | `lint/lint.py`, `lint/candidates.json`, `estate-concept-lint.timer` | first weekly triage |
| Fleet wiring (chezmoi) | done | instructions file, jsonc.tmpl entry, dot_agents skill, units, scripts.yml, sys-check | keep sys-check green |
| Validation ladder | done | execute-template, bash -n, nix opencode-config check, sys-sync, sys-check | — |
| standards-dist SC-11 projection | todo | — | add canon to standards-dist build sources |

## Resume block

State: all phases landed 2026-12-15; canon repo pushed to GitHub
(`WyattAu/estate-registries`); fleet synced; timer enabled where user
systemd exists. Open follow-ups: standards-dist projection, first lint
triage, ontology `L0` sense-split (crate tier vs context layer).

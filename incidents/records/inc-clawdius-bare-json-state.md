---
id: inc-clawdius-bare-json-state
date: 2026-12-15
class: state-envelope
invariant: inv-envelope
status: closed
---

# inc-clawdius-bare-json-state

**Detection.** ~/.local/share/clawdius/fleet-state.json is bare JSON (FINAL 2026-12-26: orphan dump, last write 2026-11-25, retired writer; shape = bare FleetState {gate_policy,registry,router}, NOT the gateway Persisted{state,review} — so the deployed eager migration correctly ignores it; file is replaced in envelope form on the first mutating fleet verb, or archives as stale November data

**Derived rule.** Durable component state carries the estate.data envelope; the gateway's own state path is env-configured and envelope-compliant since clawdius 844e1a2/516dd53 (datafmt save/load, atomic, eager legacy migration).

**Evidence.**
- `/home/wyatt/.local/share/clawdius/fleet-state.json`
- `/home/wyatt/dev/src/github.com/WyattAu/clawdius/crates/clawdius-core/src/fleet/mod.rs:78`

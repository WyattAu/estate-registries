---
id: inc-clawdius-bare-json-state
date: 2026-12-15
class: state-envelope
invariant: inv-envelope
status: closed
---

# inc-clawdius-bare-json-state

**Detection.** ~/.local/share/clawdius/fleet-state.json is bare JSON: no fmt/kind/ver envelope (OMNI-CORE review blocker); resolved-by-diagnosis 2026-12-16: orphan dump (last write 2026-11-25) from a retired writer — no reader/writer of that path exists in the current clawdius tree

**Derived rule.** Durable component state carries the estate.data envelope; the gateway's own state path is env-configured and envelope-compliant since clawdius 844e1a2/516dd53 (datafmt save/load, atomic, eager legacy migration).

**Evidence.**
- `/home/wyatt/.local/share/clawdius/fleet-state.json`
- `/home/wyatt/dev/src/github.com/WyattAu/clawdius/crates/clawdius-core/src/fleet/mod.rs:78`

---
id: inc-clawdius-bare-json-state
date: 2026-12-15
class: state-envelope
invariant: inv-envelope
status: closed
---

# inc-clawdius-bare-json-state

**Detection.** ~/.local/share/clawdius/fleet-state.json is bare JSON: no fmt/kind/ver envelope (OMNI-CORE review blocker)

**Derived rule.** Durable component state carries the estate.data envelope; clawdius fleet-state needs the datafmt save/load path.

**Evidence.**
- `/home/wyatt/.local/share/clawdius/fleet-state.json`

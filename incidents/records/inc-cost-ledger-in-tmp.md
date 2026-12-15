---
id: inc-cost-ledger-in-tmp
date: 2026-12-15
class: state-envelope
invariant: inv-envelope
status: closed
---

# inc-cost-ledger-in-tmp

**Detection.** ECC cost-tracker Stop hook writes per-session {ts, cost_usd} to /tmp/harness-cost-<session>.json, janitor-reaped after 1h idle

**Derived rule.** Cost ledgers archive to a durable location; registries mk_cost.py ingests and archives harness-cost files.

**Evidence.**
- `/home/wyatt/.local/share/ecc-skills/ecc/scripts/hooks/cost-tracker.js:63`

---
id: inc-orphan-flock-runaway
date: unrecorded
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-orphan-flock-runaway

**Detection.** 15-process orphan flock starved agent builds (>24h old, >=50% CPU)

**Derived rule.** sys-check Part 8 O-3 runaway signature watches for this class; inspect before assuming infra faults.

**Evidence.**
- `/home/wyatt/.local/share/chezmoi/scripts/sys-check:505`
- `/home/wyatt/.local/share/chezmoi/scripts/sys-check:509`

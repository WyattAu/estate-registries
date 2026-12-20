---
id: inc-zfs-mirror-degraded-unmonitored
date: 2026-12-19
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-zfs-mirror-degraded-unmonitored

**Detection.** zpool status shows pool_HDD_x2 mirror-0 DEGRADED (one member with 663 read errors) - the estate's main data pool running without redundancy - found by ssh during unrelated work; no monitor, cron, or sys-check had surfaced it

**Derived rule.** Fleet storage health must be inside the standing monitor: a DEGRADED mirror means redundancy is gone and a second member failure loses the pool. sys-check should assert zpool state ONLINE (and no DEGRADED/FAULTED strings) on every remote host it touches, alerting on any deviation.

**Evidence.**
- `~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/AGENTS.md`

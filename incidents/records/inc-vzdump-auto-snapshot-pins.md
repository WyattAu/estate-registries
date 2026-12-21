---
id: inc-vzdump-auto-snapshot-pins
date: 2026-12-17
class: state-envelope
invariant: inv-envelope
status: closed
---

# inc-vzdump-auto-snapshot-pins

**Detection.** NAS pool full twice within 24h although archives had been pruned: zfs list -t snapshot showed vzdump@auto-* snapshots pinning 68G and 28.7G of already-deleted archive blocks; the nightly recursive snapshot task captured pool_HDD_x2/vzdump.

**Derived rule.** A prune frees nothing while a snapshot pins the deleted blocks: exclude backup-target datasets from the recursive snapshot task and destroy stale @auto-* snapshots after every prune; alert on any snapshot holding >5G.

**Evidence.**
- `~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/plans/nas-services-migration.md`

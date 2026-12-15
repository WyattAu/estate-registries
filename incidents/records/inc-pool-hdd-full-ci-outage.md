---
id: inc-pool-hdd-full-ci-outage
date: 2026-12-15
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-pool-hdd-full-ci-outage

**Detection.** forgejo pushes 500 (unable to migrate objects to permanent storage) and postgres WAL writes failed; df showed pool_HDD_x2 at 100% with 413M free while du reported 582G logical

**Derived rule.** pool_HDD_x2 is ZFS-compressed (582G logical in ~45G physical): df is the signal, du lies; incompressible data (vzdump dumps, phone backups) drives physical fill. Keep vzdump pruned and confirm >5G free before large CI waves.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/SimpleInfrastructureStack/AGENTS.md`
- `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0035-forgejo-is-ci-origin-github-is-mirror.md`

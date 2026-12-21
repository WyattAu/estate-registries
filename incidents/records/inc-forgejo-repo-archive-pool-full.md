---
id: inc-forgejo-repo-archive-pool-full
date: 2026-12-21
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-forgejo-repo-archive-pool-full

**Detection.** forgejo/docker services dying while the NAS pool reads 100%: /data/gitea/repo-archive at 204.7G of regenerable per-push snapshots; LAN endpoint inconsistent or down

**Derived rule.** Regenerable caches must be bounded: enable forgejo's archive_cleanup cron (30d retention), alert at 80% pool usage, and quarantine forge data in its own dataset with a quota. A cache that can fill the disk is a bug even when every byte is regenerable.

**Evidence.**
- `~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/incident-2026-12-21-forgejo-repo-archive-pool-full.md`

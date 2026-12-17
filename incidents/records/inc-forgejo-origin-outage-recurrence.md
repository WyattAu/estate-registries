---
id: inc-forgejo-origin-outage-recurrence
date: 2026-12-17
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-forgejo-origin-outage-recurrence

**Detection.** forgejo origin 502 again within 24h of the pool-full fix: docker daemon wedged in activating (systemctl restart canceled mid-stop), pool_HDD_x2 refilled 51%->100% in under a day (~40G/day incompressible influx), then the NAS dropped no-route entirely during SSH remediation

**Derived rule.** The 90% watermark is too late for a ~40G/day influx: prune must be daily-and-automatic (NAS timer or cap the producer at source), and the watcher KPI is pool-percentage-trend, not absolute free space. A daemon wedged in 'activating' means containerd/state recovery, not another restart - that path needs console.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/estate-registries/incidents/aggregate.json`
- `/home/wyatt/.local/share/chezmoi/scripts/sys-check`

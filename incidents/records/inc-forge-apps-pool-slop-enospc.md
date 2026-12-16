---
id: inc-forge-apps-pool-slop-enospc
date: 2026-12-14
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-forge-apps-pool-slop-enospc

**Detection.** forge git/API hang while LAN web returns 200; docker ps shows containers Restarting for an hour; df on the APPS dataset shows avail 0 at 96% pool cap - treat 95%+ as the alarm line, never wait for 100%

**Derived rule.** Monitor the apps pool at the ZFS slop threshold (95%), not 100%; the emergency lever is `echo 6 > /sys/module/zfs/parameters/spa_slop_shift` (revert after cleanup); docker network corruption after a wedged daemon is fixed only by a daemon restart (live-restore is off - all containers bounce); the forge runners need a watchdog - a forge restart crash-loops them until manual restart.

**Evidence.**
- `~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/incident-2026-12-14-apps-pool-full.md`
- `~/dev/src/ssh.wyattau.com/janus/janus_docs/docs/adr/0013-ci-runner-resilience.md`
